# scripts/explanation.py
import os
import json
import re
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# ── Gemini client (new SDK) ───
_client = None

def _get_client():
    global _client
    if _client is not None:
        return _client
    try:
        from google import genai
        api_key = os.getenv("GEMINI_API_KEY2") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("⚠️  Explanation: No Gemini API key found in scripts/.env")
            return None
        _client = genai.Client(api_key=api_key)
        print(f"✅ Explanation Gemini ready (key: {api_key[:8]}...)")
        return _client
    except ImportError:
        print("⚠️  Run: pip install google-genai")
        return None
    except Exception as e:
        print(f"⚠️  Explanation Gemini init error: {e}")
        return None


# ── Main function ─────────────

def generate_explanation_llm(user_skills, role, skill_gap):

    prompt = f"""You are an expert career advisor.

User Skills:
{list(user_skills)}

Recommended Role:
{role['title']} ({role['track']})

Missing Skills:
{skill_gap.get('missing_skills', [])}

Missing Technologies:
{skill_gap.get('missing_technologies', [])}

TASK:
1. Explain WHY this role fits the user (2-3 lines)
2. Give 3-5 actionable learning steps specific to this role

Return ONLY valid JSON — no markdown, no explanation:
{{
  "why": "...",
  "roadmap": ["...", "..."]
}}"""

    try:
        client = _get_client()
        if client is None:
            raise ValueError("No Gemini client")

        from google.genai import types

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            config=types.GenerateContentConfig(
                max_output_tokens=512,
                temperature=0.4,
            ),
            contents=prompt,
        )

        content = response.text.strip()

        # Strip markdown fences if present
        content = re.sub(r"```(?:json)?", "", content).replace("```", "").strip()

        # Extract JSON object
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            content = match.group(0)

        return json.loads(content)

    except Exception as e:
        print(f"⚠️  Explanation error: {e}")
        return {
            "why": f"You are a strong fit for {role['title']} based on your existing skills and interests.",
            "roadmap": [
                f"Learn {tech}" for tech in skill_gap.get("missing_technologies", [])[:3]
            ] or [f"Study core {role['title']} fundamentals"]
        }