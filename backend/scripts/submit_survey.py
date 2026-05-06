from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from db import get_connection

router = APIRouter()


# ─────────────────────────────────────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────────────────────────────────────

class SurveySubmission(BaseModel):
    user_id: int
    option_ids: List[int]


# ─────────────────────────────────────────────────────────────────────────────
# DB HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def save_user_responses(user_id: int, option_ids: List[int]):
    """Persist survey answers. Idempotent — safe to call multiple times."""
    if not option_ids:
        raise ValueError("option_ids must not be empty")

    conn = get_connection()
    cur = conn.cursor()

    try:
        # Ensure the user profile row exists
        cur.execute("""
            INSERT INTO user_profiles (user_id)
            VALUES (%s)
            ON CONFLICT (user_id) DO NOTHING
        """, (user_id,))

        # Delete previous responses so a retake doesn't duplicate data
        cur.execute("""
            DELETE FROM user_responses WHERE user_id = %s
        """, (user_id,))

        # Insert fresh responses
        for option_id in option_ids:
            cur.execute("""
                INSERT INTO user_responses (user_id, option_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, option_id))

        conn.commit()
        print(f"✅ Saved {len(option_ids)} responses for user_id={user_id}")

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_user_responses(user_id: int) -> List[str]:
    """Return the option texts chosen by a user."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT so.option_text
        FROM user_responses ur
        JOIN survey_options so ON ur.option_id = so.id
        WHERE ur.user_id = %s
        ORDER BY ur.id
    """, (user_id,))

    data = [row[0] for row in cur.fetchall()]
    conn.close()
    return data


# ─────────────────────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/submit-survey")
def submit_survey(body: SurveySubmission):
    """
    Receive survey answers from the frontend and persist them.

    Body: { user_id: int, option_ids: [int, ...] }
    """
    if not body.option_ids:
        raise HTTPException(status_code=422, detail="option_ids must not be empty.")

    try:
        save_user_responses(body.user_id, body.option_ids)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save responses: {str(e)}")

    return {"status": "ok", "saved": len(body.option_ids)}


@router.get("/survey-responses/{user_id}")
def get_responses(user_id: int):
    """Debug endpoint — returns all option texts chosen by a user."""
    responses = get_user_responses(user_id)
    if not responses:
        raise HTTPException(status_code=404, detail="No responses found for this user.")
    return {"user_id": user_id, "responses": responses}