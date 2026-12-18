from secrets import token_urlsafe
from fastapi import HTTPException
from services.lecture_service import db_cursor, require_user, require_teacher
from repositories import group_repository as repo


def list_groups(user_id):
    with db_cursor() as cursor:
        require_user(cursor, user_id)
        return repo.get_user_groups(cursor, user_id)


def create_group(user_id, name, description):
    name, description = name.strip(), description.strip()
    if not name or len(name) > 100:
        raise HTTPException(400, "Некорректное название группы")
    if len(description) > 1000:
        raise HTTPException(400, "Слишком длинное описание")
    with db_cursor() as cursor:
        require_teacher(cursor, user_id)
        return repo.create_group(cursor, name, description, user_id)


def require_owner(cursor, user_id, group_id):
    require_teacher(cursor, user_id)
    group = repo.get_group(cursor, group_id)
    if not group:
        raise HTTPException(404, "Группа не найдена")
    if group[3] != user_id:
        raise HTTPException(403, "Вы не создатель группы")
    return group


def invite_student(user_id, group_id, email):
    with db_cursor() as cursor:
        require_owner(cursor, user_id, group_id)
        cursor.execute("""
            SELECT id FROM users
            WHERE LOWER(email) = %s AND role = 'student'
        """, (email.strip().lower(),))
        student = cursor.fetchone()
        if not student:
            raise HTTPException(404, "Ученик не найден")
        if repo.is_member(cursor, group_id, student[0]):
            raise HTTPException(400, "Ученик уже состоит в группе")
        token = token_urlsafe(32)
        repo.create_invitation(cursor, group_id, user_id, student[0], token)
        return token


def check_invitation(user_id, token):
    with db_cursor() as cursor:
        if require_user(cursor, user_id) != "student":
            raise HTTPException(403, "Только для учеников")
        invitation = repo.get_invitation(cursor, token)
        if not invitation:
            raise HTTPException(404, "Приглашение недействительно")
        if invitation[2] != user_id:
            raise HTTPException(403, "Приглашение для другого ученика")
        if invitation[3] != "pending":
            raise HTTPException(400, "Приглашение уже использовано")
        return invitation


def send_request(user_id, token):
    with db_cursor() as cursor:
        if require_user(cursor, user_id) != "student":
            raise HTTPException(403, "Только для учеников")
        if not repo.request_membership(cursor, token, user_id):
            raise HTTPException(400, "Приглашение недействительно")


def list_requests(user_id, group_id):
    with db_cursor() as cursor:
        require_owner(cursor, user_id, group_id)
        return repo.get_requests(cursor, group_id)


def accept_request(user_id, group_id, invitation_id):
    with db_cursor() as cursor:
        require_owner(cursor, user_id, group_id)
        student = repo.approve_request(cursor, group_id, invitation_id)
        if not student:
            raise HTTPException(404, "Заявка не найдена")
        if require_user(cursor, student[0]) != "student":
            raise HTTPException(403, "Пользователь не является учеником")
        repo.add_member(cursor, group_id, student[0])
