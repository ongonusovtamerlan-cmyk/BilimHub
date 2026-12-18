def get_messages(cursor, group_id):
    cursor.execute("""
        SELECT u.username, m.content, m.created_at
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.group_id = %s
        ORDER BY m.id DESC
        LIMIT 100
    """, (group_id,))
    return cursor.fetchall()[::-1]


def create_message(cursor, group_id, sender_id, content):
    cursor.execute("""
        INSERT INTO messages (group_id, sender_id, content)
        VALUES (%s, %s, %s)
    """, (group_id, sender_id, content))
