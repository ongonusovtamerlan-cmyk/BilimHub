from fastapi import HTTPException
from email_validator import validate_email, EmailNotValidError
from database import get_connection
from repositories import user_repository
from utils.security import hash_password, verify_password


def register_user(username, email, password):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email:
        raise HTTPException(400, "Заполните все поля")

    if len(username) > 100 or len(email) > 30:
        raise HTTPException(400, "Слишком длинное имя или почта")

    if len(password) < 8:
        raise HTTPException(400, "Пароль слишком короткий")

    try:
        email = validate_email(
            email,
            check_deliverability=True
        ).normalized.lower()

    except EmailNotValidError:
        raise HTTPException(400, "Некорректная электронная почта")

    if len(email) > 30:
        raise HTTPException(400, "Слишком длинная почта")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        if user_repository.user_exists(cursor, email, username):
            raise HTTPException(409, "Пользователь уже существует")

        password_hash = hash_password(password)

        user_repository.create_user(
            cursor,
            username,
            email,
            password_hash
        )

        conn.commit()

    except HTTPException:
        conn.rollback()
        raise

    except Exception as error:
        conn.rollback()

        if getattr(error, "pgcode", None) == "23505":
            raise HTTPException(409, "Пользователь уже существует")

        raise HTTPException(500, "Ошибка регистрации")

    finally:
        cursor.close()
        conn.close()


def authenticate_user(email, password):
    email = email.strip().lower()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        user = user_repository.get_user_by_email(cursor, email)

        if user is None:
            raise HTTPException(401, "Неверная почта или пароль")

        if not verify_password(password, user[2]):
            raise HTTPException(401, "Неверная почта или пароль")

        return {
            "id": user[0],
            "username": user[1],
            "role": user[3]
        }

    finally:
        cursor.close()
        conn.close()


def get_profile(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        user = user_repository.get_user_by_id(cursor, user_id)

        if user is None:
            raise HTTPException(404, "Пользователь не найден")

        return {
            "username": user[0],
            "email": user[1],
            "role": user[2],
            "created_at": user[3]
        }

    finally:
        cursor.close()
        conn.close()


def get_role(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        return user_repository.get_user_role(cursor, user_id)

    finally:
        cursor.close()
        conn.close()