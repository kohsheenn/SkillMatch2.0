# scripts/chatbot.py

# ❌ REMOVE THIS LINE (causes circular import)
# from scripts.services.chat_wrapper import get_chat_reply


# Dummy initializer (keeps your main.py stable)
def init_gemini():
    return None


# Main interface used by FastAPI
def ask_llm(model, system_prompt, message, history=None):
    try:
        # 👉 TEMP: simple fallback response (since wrapper removed)
        return f"[AI Reply] {message}"

    except Exception as e:
        return f"Chatbot error: {str(e)}"


# Optional system prompt (used in main.py)
SYSTEM_PROMPT = "You are a helpful AI career assistant for SkillMatch."