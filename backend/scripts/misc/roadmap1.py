import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from db import get_connection
# Import RL services to track interest vectors[cite: 12]
from scripts.services.rl_service import update_model
from scripts.algorithms.context_builder import build_context_vector

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-1.5-flash")

def get_user_skills(user_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT so.option_text FROM user_responses ur
        JOIN survey_options so ON ur.option_id = so.id
        WHERE ur.user_id = %s
    """, (user_id,))
    skills = [row[0] for row in cur.fetchall()]
    conn.close()
    return skills

def generate_roadmap_llm(user_id, role, skill_gap):
    user_skills = get_user_skills(user_id)
    
    prompt = f"""
    You are a Senior Technical Lead. 
    User wants to be: {role['title']}
    Current Skills: {user_skills}
    Missing Gaps: {skill_gap.get('missing_skills', [])}

    TASK: Generate a multi-node, step-by-step roadmap.
    - DO NOT suggest basics.
    - Focus on advanced implementation of the missing gaps.
    - Return a JSON list of topics, each containing multiple specific tasks.
    """
    try:
        response = model.generate_content(prompt)
        content = response.text.strip()
        if "```" in content:
            content = content.split("```")[1].replace("json", "").strip()
        return json.loads(content)
    except Exception as e:
        return [{"topic": "Specialized Training", "tasks": [{"task": f"Mastering {role['title']}", "duration": "4 weeks"}]}]

def generate_adaptive_roadmap(user_id, role, skill_gap, user_data=None):
    """
    Integrates LinUCB tracking: Reward the model when a specific path is chosen[cite: 12, 13]
    """
    # 1. Update LinUCB context vector to reflect interest in this track[cite: 12, 13]
    if user_data:
        context = build_context_vector(user_data, role)
        update_model(context, reward=1.0) # High reward for explicit career choice

    roadmap = generate_roadmap_llm(user_id, role, skill_gap)
    
    # Save logic remains exactly as per your db schema
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM user_roadmap WHERE user_id = %s", (user_id,))
    for section in roadmap:
        for t in section["tasks"]:
            cur.execute("""
                INSERT INTO user_roadmap (user_id, role_id, track, topic, task, duration)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (user_id, role["role_id"], role.get("track", "IT"), section["topic"], t["task"], t["duration"]))
    conn.commit()
    conn.close()
    return roadmap


def get_user_roadmap(user_id):
    conn = get_connection()
    cur = conn.cursor()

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
            "task": task,
            "duration": duration,
            "completed": completed
        })

    return roadmap


def mark_task_done(user_id, task):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE user_roadmap
        SET completed = TRUE
        WHERE user_id = %s AND task = %s
    """, (user_id, task))

    conn.commit()
    conn.close()

    return {"message": "Task completed"}