# scripts/chatbot.py
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

SYSTEM_PROMPT = """You are SkillMatch Assistant, an expert AI career advisor.

You help users with:
- Role → Skills: What skills are needed for a specific role?
- Skills → Roles: Given skills, what roles suit the user?
- Career transitions: What roles can someone move into?
- Skill gap analysis: What should someone learn next?

Be concise, specific, and actionable. Use bullet points where helpful."""


def init_gemini():
    api_key = os.getenv("GEMINI_API_KEY2") or os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("❌ No Gemini API key found in backend/scripts/.env")
        print(f"   Keys present: {[k for k in os.environ if 'GEMINI' in k]}")
        return None

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        print(f"✅ Gemini initialized (key: {api_key[:8]}...)")
        return client

    except ImportError:
        print("❌ google-genai not installed.")
        print("   Run: source SM/bin/activate && pip install google-genai")
        return None
    except Exception as e:
        print(f"❌ Gemini init failed: {e}")
        return None


def ask_llm(client, system_prompt, message, history=None):
    if client is None:
        return "⚠️ AI not connected. Check GEMINI_API_KEY2 in backend/scripts/.env"

    try:
        from google.genai import types

        contents = []

        if history:
            for turn in history:
                role = "user" if turn.get("role") == "user" else "model"
                text = turn.get("text", "")
                if text:
                    contents.append(
                        types.Content(role=role, parts=[types.Part(text=text)])
                    )

        contents.append(
            types.Content(role="user", parts=[types.Part(text=message)])
        )

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_prompt or SYSTEM_PROMPT,
                max_output_tokens=1024,
                temperature=0.7,
            ),
            contents=contents,
        )

        return response.text

    except Exception as e:
        print(f"❌ Gemini call failed: {e}")
        return f"Gemini error: {str(e)}"