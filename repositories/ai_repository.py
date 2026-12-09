from config import ALLOWED_SUBJECTS


def get_learning_materials(cursor):
    cursor.execute("""
        SELECT lectures.id,
               lectures.title,
               lectures.content,
               subjects.name
        FROM lectures
        JOIN subjects
            ON lectures.subject_id = subjects.id
        WHERE lectures.subject_id IN %s
        AND lectures.content IS NOT NULL
        AND lectures.content <> ''
        ORDER BY lectures.id
    """, (ALLOWED_SUBJECTS,))

    return cursor.fetchall()