import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv
from db import get_connection
from scripts.services.rl_service import update_model
from scripts.algorithms.context_builder import build_context_vector

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")


# ── Fetch user's survey-derived skills from DB ────────────────────────────────
def get_user_skills(user_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT so.option_text
        FROM user_responses ur
        JOIN survey_options so ON ur.option_id = so.id
        WHERE ur.user_id = %s
    """, (user_id,))
    skills = [row[0] for row in cur.fetchall()]
    conn.close()
    return skills


# ── Robust JSON extractor ─────────────────────────────────────────────────────
def extract_json(text: str):
    """
    Handles all the ways Gemini wraps JSON:
      ```json … ```   |   ``` … ```   |   raw JSON
    Returns a Python object or raises ValueError.
    """
    # Strip fenced code blocks
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()

    # Sometimes Gemini adds commentary before/after the array
    # Find first '[' … last ']'
    start = text.find("[")
    end   = text.rfind("]")
    if start != -1 and end != -1:
        text = text[start : end + 1]

    return json.loads(text)


# ── Validate / normalise the parsed roadmap ───────────────────────────────────
def normalise_roadmap(raw) -> list:
    """
    Ensures the roadmap is:
      [ { "topic": str, "tasks": [ { "task": str, "duration": str } ] } ]
    Handles common Gemini variations gracefully.
    """
    if not isinstance(raw, list):
        raise ValueError("Top-level JSON is not a list")

    result = []
    for section in raw:
        if not isinstance(section, dict):
            continue

        topic = (
            section.get("topic")
            or section.get("phase")
            or section.get("stage")
            or section.get("name")
            or "General"
        )

        raw_tasks = (
            section.get("tasks")
            or section.get("steps")
            or section.get("items")
            or []
        )

        tasks = []
        for t in raw_tasks:
            if isinstance(t, str):
                tasks.append({"task": t, "duration": "1–2 weeks"})
            elif isinstance(t, dict):
                task_name = (
                    t.get("task")
                    or t.get("name")
                    or t.get("title")
                    or t.get("step")
                    or str(t)
                )
                duration = (
                    t.get("duration")
                    or t.get("time")
                    or t.get("estimate")
                    or "1–2 weeks"
                )
                tasks.append({"task": task_name, "duration": duration})

        if tasks:
            result.append({"topic": str(topic), "tasks": tasks})

    if not result:
        raise ValueError("Roadmap parsed but contained no usable sections")

    return result


# ── Gemini LLM call 
# ONLY showing modified parts — rest stays same

def generate_roadmap_llm(user_id, role, skill_gap, extra_user_skills=None):
    user_skills = get_user_skills(user_id)
    all_user_skills = list(set(user_skills + (extra_user_skills or [])))

    missing_skills = skill_gap.get("missing_skills", [])
    missing_tech   = skill_gap.get("missing_technologies", [])

    prompt = f"""You are a Senior Technical Lead creating a personalised learning roadmap.

        TARGET ROLE: {role['title']}

        USER'S CURRENT SKILLS: {all_user_skills}

        SKILL GAPS:
        - Core technical skills: {missing_skills}
        - Technologies: {missing_tech}

        INSTRUCTIONS:
        - Focus ONLY on technical skills and technologies
        - DO NOT include soft skills like communication, teamwork, etc.
        - Create 4–5 structured phases
        - Each phase must have 3–4 actionable tasks
        - Each task must include duration

        STRICT JSON OUTPUT ONLY
        """

    for attempt in range(3):
        try:
            response = model.generate_content(prompt)
            raw      = normalise_roadmap(extract_json(response.text))
            print(f"✅ Roadmap generated: {len(raw)} phases")
            return raw
        except Exception as e:
            print(f"⚠️  Attempt {attempt + 1} failed: {e}")
            if attempt == 2:
                # Final fallback — structured and meaningful, not just one bubble
                print("🔄 Using structured fallback roadmap")
                return _fallback_roadmap(role, missing_skills, missing_tech)

    return _fallback_roadmap(role, missing_skills, missing_tech)


def _fallback_roadmap(role, missing_skills, missing_tech):

    return [
        {
            "topic": "Foundations",
            "tasks": [
                {"task": f"Learn and practice {s}", "duration": "1–2 weeks"}
                for s in missing_skills[:3]
            ],
        },
        {
            "topic": "Core Development",
            "tasks": [
                {"task": f"Build modules using {t}", "duration": "2 weeks"}
                for t in missing_tech[:2]
            ] + [
                {"task": "Design REST APIs and backend structure", "duration": "1–2 weeks"},
            ],
        },
        {
            "topic": "Projects",
            "tasks": [
                {"task": f"Build an end-to-end {role['title']} project", "duration": "3–4 weeks"},
                {"task": "Write documentation", "duration": "1 week"},
            ],
        },
        {
            "topic": "Deployment",
            "tasks": [
                {"task": "Deploy using Docker/cloud", "duration": "1–2 weeks"},
                {"task": "Implement CI/CD", "duration": "1 week"},
            ],
        },
        {
            "topic": "Interview Prep",
            "tasks": [
                {"task": "Solve DSA problems", "duration": "2 weeks"},
                {"task": "Mock interviews + system design", "duration": "2 weeks"},
            ],
        },
    ]

# ── Persist roadmap to DB ─────────────────────────────────────────────────────
def save_roadmap(user_id, role, roadmap):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM user_roadmap WHERE user_id = %s", (user_id,))

    for section in roadmap:
        topic = section["topic"]
        for t in section["tasks"]:
            cur.execute("""
                INSERT INTO user_roadmap (user_id, role_id, track, topic, task, duration)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                user_id,
                role["role_id"],
                role.get("track", "IT"),
                topic,
                t["task"],
                t["duration"],
            ))

    conn.commit()
    conn.close()


# ── Public entry point ─
def generate_adaptive_roadmap(user_id, role, skill_gap, user_data=None):
    """
    1. Optionally update LinUCB with the user's career-track choice
    2. Call Gemini to generate a structured, multi-phase roadmap
    3. Save to DB
    4. Return the roadmap list directly (so the API can pass it straight to the frontend)
    """
    extra_skills = (user_data or {}).get("skills", [])

    # LinUCB reward — only when user_data provided (explicit role pick).
    # build_context_vector needs role["skills"] + role["technologies"];
    # default to [] when called from the recommendation pipeline (no lists passed).
    if user_data:
        role_for_ctx = {
            "skills":       role.get("skills", []),
            "technologies": role.get("technologies", []),
            "track":        role.get("track", "systems"),
        }
        context = build_context_vector(user_data, role_for_ctx)
        update_model(context, reward=1.0)

    roadmap = generate_roadmap_llm(user_id, role, skill_gap, extra_user_skills=extra_skills)
    save_roadmap(user_id, role, roadmap)
    return roadmap


# ── Fetch persisted roadmap (grouped by topic) ────────────────────────────────
def get_user_roadmap(user_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        SELECT topic, task, duration, completed
        FROM user_roadmap
        WHERE user_id = %s
        ORDER BY topic
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()

    roadmap = {}
    for topic, task, duration, completed in rows:
        if topic not in roadmap:
            roadmap[topic] = []
        roadmap[topic].append({
            "task":      task,
            "duration":  duration,
            "completed": completed,
        })
    return roadmap


# ── Mark task complete ─
def mark_task_done(user_id, task):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        UPDATE user_roadmap SET completed = TRUE
        WHERE user_id = %s AND task = %s
    """, (user_id, task))
    conn.commit()
    conn.close()
    return {"message": "Task completed"}