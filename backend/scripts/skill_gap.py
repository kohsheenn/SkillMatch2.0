import os
import json
from db import get_connection

def get_skill_gap(role_id, user_skills):
    conn = get_connection()
    cur = conn.cursor()

    try:
        # 1. Fetch Role Requirements
        cur.execute("""
            SELECT s.name FROM role_skills rs
            JOIN skills s ON rs.skill_id = s.id
            WHERE rs.role_id = %s
        """, (role_id,))
        role_skills_req = [row[0].strip().lower() for row in cur.fetchall()]

        cur.execute("""
            SELECT t.name FROM role_technologies rt
            JOIN technologies t ON rt.tech_id = t.id
            WHERE rt.role_id = %s
        """, (role_id,))
        role_tech_req = [row[0].strip().lower() for row in cur.fetchall()]

        # 2. Strict Normalization for Comparison
        user_skills_clean = {s.lower().strip().replace(".js", "") for s in user_skills}
        
        # 3. Identify UNIQUE Missing Skills/Tech in one pass
        unique_gaps = set()
        for item in (role_skills_req + role_tech_req):
            if item.replace(".js", "") not in user_skills_clean:
                unique_gaps.add(item)

        # 4. Return clean, deduplicated list
        final_list = sorted(list(unique_gaps))

        return {
            "missing_skills": final_list[:8], # UI will render these once
            "missing_technologies": [],       # Merged into missing_skills to prevent UI dupes
            "soft_skills": []
        }

    finally:
        conn.close()