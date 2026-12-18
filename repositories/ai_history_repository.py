def get_user_history(cursor, user_id):
    cursor.execute(
        """
        SELECT id, question, answer, created_at, lecture_id
        FROM ai_history
        WHERE user_id = %s
        ORDER BY id DESC
        """,
        (user_id,)
    )

    return cursor.fetchall()


def save_history(cursor, user_id, question, answer, lecture_id=None):
    cursor.execute(
        """
        INSERT INTO ai_history
        (user_id, lecture_id, question, answer, created_at)
        VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
        """,
        (user_id, lecture_id, question, answer)
    )