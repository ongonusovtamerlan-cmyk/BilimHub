from database import get_connection
from repositories import ai_history_repository


def save_ai_history(user_id, question, answer, lecture_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        ai_history_repository.save_history(
            cursor,
            user_id,
            question,
            answer,
            lecture_id
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def get_ai_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return ai_history_repository.get_user_history(
            cursor,
            user_id
        )

    finally:
        cursor.close()
        conn.close()
    