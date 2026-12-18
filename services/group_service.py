from fastapi import HTTPException
from services.lecture_service import db_cursor, require_user, require_teacher
from repositories import group_repository


def list_groups(user_id):
    with db_cursor() as cursor:
        require_user(cursor, user_id)
        return group_repository.get_user_groups(cursor, user_id)


def create_group(user_id, name, description):
    name = name.strip()
    description = description.strip()

    if not name or len(name) > 100:
        raise HTTPException(400, "Некорректное название группы")

    if len(description) > 1000:
        raise HTTPException(400, "Слишком длинное описание")

    with db_cursor() as cursor:
        require_teacher(cursor, user_id)
        return group_repository.create_group(
            cursor, name, description, user_id
        )