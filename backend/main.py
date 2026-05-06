from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
import hashlib

from scripts.submit_survey import SurveySubmission, save_user_responses
from scripts.recommendation_engine import recommend_user
from scripts.roadmap import generate_adaptive_roadmap, get_user_roadmap, mark_task_done
from scripts.services.rl_service import init_model, update_model
from scripts.skill_gap import get_skill_gap
from scripts.algorithms.context_builder import build_context_vector
from db import get_connection
from scripts import chatbot as chatbot_script


# ── Lifespan: boot RL model ───
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🧠 Initializing RL Model (LinUCB)…")
    init_model(n_features=12)
    yield


app = FastAPI(title="SkillMatch 2.0 API", lifespan=lifespan)

# ── CORS ───────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ══
# AUTH
# ══

@app.post("/auth/signup")
def signup(payload: dict):
    email = payload.get("email")
    password = payload.get("password")
    name = payload.get("name", "New User")

    if not email or not password:
        raise HTTPException(status_code=400, detail="email and password required")

    pw_hash = hashlib.sha256(password.encode()).hexdigest()

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        cur.execute("""
            INSERT INTO users (email, password_hash)
            VALUES (%s, %s)
            ON CONFLICT (email) DO NOTHING
            RETURNING id
        """, (email, pw_hash))

        row = cur.fetchone()

        if row:
            user_id = row[0]
        else:
            cur.execute(
                "SELECT id FROM users WHERE email=%s",
                (email,)
            )
            user_id = cur.fetchone()[0]

        conn.commit()

        user_data = {
            "id": user_id,
            "user_id": user_id,
            "email": email,
            "name": name,
        }

        return {
            "token": "session_active",
            "user": user_data,

            # IMPORTANT:
            # makes old frontend parsers work too
            "id": user_id,
            "user_id": user_id,
        }

    finally:
        cur.close()
        conn.close()


@app.post("/auth/login")
def login(payload: dict):
    email = payload.get("email")
    password = payload.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="email and password required")

    pw_hash = hashlib.sha256(password.encode()).hexdigest()

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id, password_hash, email
            FROM users
            WHERE email = %s
        """, (email,))

        row = cur.fetchone()

        if not row or row[1] != pw_hash:
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials"
            )

        user_id = row[0]

        user_data = {
            "id": user_id,
            "user_id": user_id,
            "email": row[2],
            "name": email.split("@")[0],
        }

        return {
            "token": "session_active",
            "user": user_data,

            # compatibility fields
            "id": user_id,
            "user_id": user_id,
        }

    finally:
        cur.close()
        conn.close()

# ══
@app.get("/survey")
def get_survey():
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT
                q.id,
                q.question,
                so.id,
                so.option_text
            FROM survey_questions q
            LEFT JOIN survey_options so
            ON q.id = so.question_id
            ORDER BY q.id, so.id
        """)

        rows = cur.fetchall()

        survey_map = {}

        for q_id, question, opt_id, opt_text in rows:

            if q_id not in survey_map:
                survey_map[q_id] = {
                    "id": q_id,
                    "question": question,
                    "options": []
                }

            # IMPORTANT:
            # scale questions have NO options
            if opt_id is not None:
                survey_map[q_id]["options"].append({
                    "id": opt_id,
                    "label": opt_text
                })

        return list(survey_map.values())

    except Exception as e:
        print("❌ Survey fetch error:", e)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        cur.close()
        conn.close()

@app.post("/submit-survey")
def submit_survey(data: SurveySubmission):
    save_user_responses(data.user_id, data.option_ids)
    return {"message": "Survey saved", "user_id": data.user_id}


# ══
# RECOMMENDATIONS  (LinUCB re-ranks internally)
# ══

@app.get("/recommend/{user_id}")
def recommend(user_id: int):
    """
    Runs the full pipeline:
    Survey signals → role scores → LinUCB re-ranking → skill gap → Gemini explanation
    """
    return recommend_user(user_id)


# ══
# DATA LISTS  (for Roadmap form dropdowns / chips)
# ══

@app.get("/roles-list")
def get_roles_list():
    """All roles from the roles table — used for the searchable dropdown."""
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT id, title FROM roles ORDER BY title ASC")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1]} for r in rows]


@app.get("/skills-list")
def get_skills_list():
    """All skills from the skills table — used for the skill-bubble selector."""
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("SELECT id, name FROM skills ORDER BY name ASC")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1]} for r in rows]


# ══
# ROADMAP  — single clean endpoint
# ══

@app.post("/roadmap/generate/{user_id}")
def generate_custom_roadmap(user_id: int, payload: dict):
    """
    Frontend sends:
      { role_id, skill_ids: [...db_ids], custom_skills: [...strings] }

    Pipeline:
      1. Resolve DB skill names for the selected skill_ids
      2. Merge with free-text custom_skills → full user skill list
      3. Run get_skill_gap(role_id, all_user_skills) for a real gap
      4. Build a LinUCB context vector and fire update_model(reward=1.0)
         so the RL layer learns this user prefers this track
      5. Call generate_adaptive_roadmap → Gemini LLM → save to DB
      6. Return the structured roadmap
    """
    role_id      = payload.get("role_id")
    db_skill_ids = payload.get("skill_ids", [])
    custom_tech  = payload.get("custom_skills", [])

    if not role_id:
        raise HTTPException(status_code=400, detail="role_id is required")

    conn = get_connection()
    cur  = conn.cursor()

    try:
        # 1. Resolve DB skill names
        if db_skill_ids:
            cur.execute("SELECT name FROM skills WHERE id = ANY(%s)", (db_skill_ids,))
            db_skill_names = [row[0] for row in cur.fetchall()]
        else:
            db_skill_names = []

        # 2. Merge all user skills
        all_user_skills = db_skill_names + [s.lower() for s in custom_tech]

        # 3. Real skill gap from DB
        gap = get_skill_gap(role_id, all_user_skills)

        # 4. Fetch role title + track for LinUCB context
        cur.execute("""
            SELECT r.title, COALESCE(d.track, 'systems') as track
            FROM roles r
            LEFT JOIN dynamic_it_roles d ON r.id = d.role_id
            WHERE r.id = %s
        """, (role_id,))
        row = cur.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail=f"Role {role_id} not found")

        role_title, role_track = row[0], row[1]

        # Fetch role's own skills/tech lists so context vector is accurate
        cur.execute("""
            SELECT s.name FROM role_skills rs
            JOIN skills s ON rs.skill_id = s.id WHERE rs.role_id = %s
        """, (role_id,))
        role_skill_names = [r[0].lower() for r in cur.fetchall()]

        cur.execute("""
            SELECT t.name FROM role_technologies rt
            JOIN technologies t ON rt.tech_id = t.id WHERE rt.role_id = %s
        """, (role_id,))
        role_tech_names = [r[0].lower() for r in cur.fetchall()]

    finally:
        conn.close()

    # 5. LinUCB update — reward this track choice so future re-rankings improve
    user_profile = {
        "skills": all_user_skills,
        "technologies": custom_tech,
    }
    role_profile = {
        "skills": role_skill_names,
        "technologies": role_tech_names,
        "track": role_track,
    }
    context = build_context_vector(user_profile, role_profile)
    update_model(context, reward=1.0)

    # 6. Generate and persist roadmap
    role_info = {"role_id": role_id, "title": role_title, "track": role_track}
    roadmap   = generate_adaptive_roadmap(
        user_id,
        role_info,
        gap,
        user_data=user_profile,
    )

    # Return both the raw roadmap list AND a summary the frontend can display
    return {
        "roadmap": roadmap,
        "role": role_title,
        "track": role_track,
        "skill_gap": gap,
        "rl_updated": True,   # lets the frontend show the LinUCB badge
    }


@app.get("/roadmap/{user_id}")
def get_roadmap(user_id: int):
    """Fetch the persisted roadmap for a user (grouped by topic)."""
    return get_user_roadmap(user_id)


@app.post("/roadmap/{user_id}/complete")
def complete_task(user_id: int, payload: dict):
    """Mark a single task as done (updates user_roadmap.completed in DB)."""
    task = payload.get("task")
    if not task:
        raise HTTPException(status_code=400, detail="task is required")
    return mark_task_done(user_id, task)


# ══
# CHAT  — calls your real chatbot.py → Gemini
# ══

@app.post("/chat")
def chat(payload: dict):
    """
    Proxies free-text messages to the Gemini-based chatbot (chatbot.py).
    Frontend sends: { message, history?: [{role, text}] }
    """
    message = payload.get("message", "").strip()
    if not message:
        raise HTTPException(status_code=400, detail="message is required")

    model = chatbot_script.init_gemini()
    system_prompt = getattr(chatbot_script, "SYSTEM_PROMPT", "You are a helpful assistant.")

    # Convert frontend history format → Gemini history format
    raw_history = payload.get("history", [])
    gemini_history = [
        {"role": "user" if h["role"] == "user" else "model",
         "parts": [{"text": h["text"]}]}
        for h in raw_history
    ]

    reply = chatbot_script.ask_llm(model, system_prompt, message, history=gemini_history)
    return {"reply": reply}


# ══
# HEALTH
# ══

@app.get("/health")
def health():
    return {"status": "ok"}