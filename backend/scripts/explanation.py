import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai

env_path = Path(__file__).parent / ".env"

load_dotenv(dotenv_path=env_path)

# Gemini Client

api_key = os.getenv("GEMINI_API_KEY2") or os.getenv("GEMINI_API_KEY")

print("🔍 Explanation API Key Exists:", bool(api_key))

client = genai.Client(api_key=api_key)

# GEMINI EXPLANATION + ROADMAP
def generate_explanation_llm(user_skills, role, skill_gap):

    prompt = f"""
You are an expert career advisor.

User Skills:
{list(user_skills)}

Recommended Role:
{role['title']} ({role['track']})

Missing Skills:
{skill_gap.get('missing_skills', [])}

Missing Technologies:
{skill_gap.get('missing_technologies', [])}

TASK:
1. Explain WHY this role fits the user (2–3 lines)
2. Give 3–5 actionable learning steps

Return ONLY JSON in this format:

{{
  "why": "...",
  "roadmap": ["...", "..."]
}}
"""

    try:

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt
        )

        content = response.text.strip()

        # Clean markdown json blocks
        if "```" in content:
            content = content.split("```")[1]
            content = content.replace("json", "").strip()

        return json.loads(content)

    except Exception as e:

        print("Gemini explanation error:", e)

        return {
            "why": f"You are a good fit for {role['title']} based on your skills.",
            "roadmap": [
                f"Learn {tech}"
                for tech in skill_gap.get("missing_technologies", [])[:3]
            ]
        }