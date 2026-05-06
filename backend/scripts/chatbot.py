import os
from pathlib import Path
from dotenv import load_dotenv


# Load .env correctly

# .env is inside backend/scripts/.env
env_path = Path(__file__).parent / ".env"

# ACTUALLY LOAD THE FILE
load_dotenv(dotenv_path=env_path)


SYSTEM_PROMPT = """You are SkillMatch Assistant, an expert AI career advisor.

You help users with:
- Role → Skills
- Skills → Roles
- Career transitions
- Skill gap analysis
- Learning roadmaps

Be concise, practical, and helpful.
"""


# Gemini Init

def init_gemini():
    api_key = os.getenv("GEMINI_API_KEY")

    print(f"🔍 Loading .env from: {env_path}")
    print(f"🔍 API Key Exists: {bool(api_key)}")

    if not api_key:
        print("❌ No Gemini API key found")
        return None

    try:
        from google import genai

        client = genai.Client(api_key=api_key)

        print("✅ Gemini initialized successfully")

        return client

    except ImportError:
        print("❌ google-genai not installed")
        print("Run: pip install google-genai")
        return None

    except Exception as e:
        print(f"❌ Gemini init error: {e}")
        return None


# Ask LLM

def ask_llm(client, system_prompt, message, history=None):

    if client is None:
        return "⚠️ Gemini client not initialized"

    try:
        from google.genai import types

        contents = []

        # Add previous conversation history
        if history:
            for turn in history:

                role = turn.get("role", "user")
                text = turn.get("text", "")

                if text:
                    contents.append(
                        types.Content(
                            role="user" if role == "user" else "model",
                            parts=[
                                types.Part(text=text)
                            ]
                        )
                    )

        # Add current message
        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part(text=message)
                ]
            )
        )

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_prompt or SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=1024,
            ),
            contents=contents,
        )

        return response.text

    except Exception as e:
        print(f"❌ Gemini call failed: {e}")
        return f"Gemini error: {str(e)}"