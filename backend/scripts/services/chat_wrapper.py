# scripts/services/chat_wrapper.py

from scripts.chatbot import ask_llm, init_gemini, SYSTEM_PROMPT


model = None

def get_chat_reply(message: str):
    global model

    try:
        if model is None:
            model = init_gemini()

        reply = ask_llm(
            model,
            SYSTEM_PROMPT,
            message,
            history=None
        )

        return {"reply": reply}

    except Exception as e:
        return {"reply": f"Chat error: {str(e)}"}