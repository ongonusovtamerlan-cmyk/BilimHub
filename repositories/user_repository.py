def get_user_by_email(cursor, email):
    cursor.execute("""
        SELECT id, username, password_hash, role
        FROM users
        WHERE LOWER(email) = %s
    """, (email,))

    return cursor.fetchone()


def get_user_by_id(cursor, user_id):
    cursor.execute("""
        SELECT username, email, role, created_at
        FROM users
        WHERE id = %s
    """, (user_id,))

    return cursor.fetchone()


def user_exists(cursor, email, username):
    cursor.execute("""
        SELECT id
        FROM users
        WHERE LOWER(email) = %s OR username = %s
    """, (email, username))

    return cursor.fetchone() is not None


def create_user(cursor, username, email, password_hash):
    cursor.execute("""
        INSERT INTO users
        (username, email, password_hash, role, created_at)
        VALUES (%s, %s, %s, %s, CURRENT_TIMESTAMP)
    """, (
        username,
        email,
        password_hash,
        "student"
    ))


def get_user_role(cursor, user_id):
    cursor.execute("""
        SELECT role
        FROM users
        WHERE id = %s
    """, (user_id,))

    user = cursor.fetchone()

    return user[0] if user else None