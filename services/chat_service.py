from fastapi import HTTPException
from services.lecture_service import db_cursor, require_user
from repositories import group_repository, chat_repository


def require_group_access(cursor, user_id, group_id):
    require_user(cursor, user_id)
    group = group_repository.get_group(cursor, group_id)

    if not group:
        raise HTTPException(404, "Группа не найдена")

    if group[3] != user_id:
        if not group_repository.is_member(cursor, group_id, user_id):
            raise HTTPException(403, "Вы не участник группы")

    return group


def get_chat(user_id, group_id):
    with db_cursor() as cursor:
        group = require_group_access(cursor, user_id, group_id)
        messages = chat_repository.get_messages(cursor, group_id)
        return group, messages


def send_message(user_id, group_id, content):
    content = content.strip()

    if not content or len(content) > 2000:
        raise HTTPException(400, "Некорректное сообщение")

    with db_cursor() as cursor:
        require_group_access(cursor, user_id, group_id)
        chat_repository.create_message(cursor, group_id, user_id, content)
