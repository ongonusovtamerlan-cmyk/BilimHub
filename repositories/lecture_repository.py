from config import ALLOWED_SUBJECTS


def get_lectures(cursor, subject_id="", search=""):
    query = """
        SELECT lectures.id,
               lectures.title,
               subjects.name
        FROM lectures
        JOIN subjects
            ON lectures.subject_id = subjects.id
        WHERE subjects.id IN %s
    """

    params = [ALLOWED_SUBJECTS]

    if subject_id:
        query += " AND subjects.id = %s"
        params.append(int(subject_id))

    if search.strip():
        query += """
            AND strpos(
                LOWER(lectures.title),
                LOWER(%s)
            ) > 0
        """

        params.append(search.strip())

    query += " ORDER BY lectures.created_at DESC"

    cursor.execute(query, params)

    return cursor.fetchall()


def get_lecture_by_id(cursor, lecture_id):
    cursor.execute("""
        SELECT lectures.title,
               lectures.content,
               subjects.name,
               users.username,
               lectures.file_path,
               lectures.author_id
        FROM lectures
        JOIN subjects
            ON lectures.subject_id = subjects.id
        JOIN users
            ON lectures.author_id = users.id
        WHERE lectures.id = %s
        AND lectures.subject_id IN %s
    """, (lecture_id, ALLOWED_SUBJECTS))

    return cursor.fetchone()


def create_lecture(
    cursor,
    subject_id,
    author_id,
    title,
    content,
    file_path
):
    cursor.execute("""
        INSERT INTO lectures
        (subject_id, author_id, title, content,
         file_path, created_at)
        VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
    """, (
        subject_id,
        author_id,
        title,
        content,
        file_path
    ))


def get_owned_lecture(cursor, lecture_id, user_id):
    cursor.execute("""
        SELECT lectures.title,
               lectures.content,
               lectures.subject_id,
               lectures.file_path
        FROM lectures
        JOIN users
            ON lectures.author_id = users.id
        WHERE lectures.id = %s
        AND lectures.author_id = %s
        AND users.role = 'teacher'
        AND lectures.subject_id IN %s
        FOR UPDATE OF lectures
    """, (
        lecture_id,
        user_id,
        ALLOWED_SUBJECTS
    ))

    return cursor.fetchone()


def update_lecture(
    cursor,
    lecture_id,
    author_id,
    title,
    subject_id,
    content
):
    cursor.execute("""
        UPDATE lectures
        SET title = %s,
            subject_id = %s,
            content = %s
        WHERE id = %s
        AND author_id = %s
    """, (
        title,
        subject_id,
        content,
        lecture_id,
        author_id
    ))


def delete_lecture(cursor, lecture_id, author_id):
    cursor.execute("""
        DELETE FROM lectures
        WHERE id = %s
        AND author_id = %s
    """, (lecture_id, author_id))


def get_lecture_file(cursor, lecture_id):
    cursor.execute("""
        SELECT file_path
        FROM lectures
        WHERE id = %s
        AND subject_id IN %s
    """, (lecture_id, ALLOWED_SUBJECTS))

    return cursor.fetchone()
