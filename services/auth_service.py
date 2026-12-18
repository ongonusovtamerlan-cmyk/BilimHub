from fastapi import HTTPException
from email_validator import validate_email, EmailNotValidError
from database import db_cursor
from repositories import user_repository
from utils.security import hash_password, verify_password


def register_user(username, email, password):
    username, email = username.strip(), email.strip().lower()

    if not username or not email:
        raise HTTPException(400, "Заполните все поля")

    if len(username) > 100 or len(email) > 30:
        raise HTTPException(400, "Слишком длинное имя или почта")

    if len(password) < 8:
        raise HTTPException(400, "Пароль слишком короткий")

    try:
        email = validate_email(email, check_deliverability=True).normalized.lower()
    except EmailNotValidError:
        raise HTTPException(400, "Некорректная электронная почта")

    if len(email) > 30:
        raise HTTPException(400, "Слишком длинная почта")

    try:
        with db_cursor() as cursor:
            if user_repository.user_exists(cursor, email, username):
                raise HTTPException(409, "Пользователь уже существует")
            user_repository.create_user(
                cursor, username, email, hash_password(password)
            )
    except HTTPException:
        raise
    except Exception as error:
        if getattr(error, "pgcode", None) == "23505":
            raise HTTPException(409, "Пользователь уже существует")
        raise HTTPException(500, "Ошибка регистрации")


def authenticate_user(email, password):
    with db_cursor() as cursor:
        user = user_repository.get_user_by_email(cursor, email.strip().lower())

        if not user or not verify_password(password, user[2]):
            raise HTTPException(401, "Неверная почта или пароль")

        return {
            "id": user[0],
            "username": user[1],
            "role": user[3]
        }


def get_profile(user_id):
    with db_cursor() as cursor:
        user = user_repository.get_user_by_id(cursor, user_id)

        if not user:
            raise HTTPException(404, "Пользователь не найден")

        return dict(zip(("username", "email", "role", "created_at"), user))


def get_role(user_id):
    with db_cursor() as cursor:
        return user_repository.get_user_role(cursor, user_id)
