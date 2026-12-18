from database import db_cursor
from repositories import ai_history_repository


def save_ai_history(user_id, question, answer, lecture_id=None):
    with db_cursor() as cursor:
        ai_history_repository.save_history(
            cursor, user_id, question, answer, lecture_id
        )


def get_ai_history(user_id):
    with db_cursor() as cursor:
        return ai_history_repository.get_user_history(cursor, user_id)
