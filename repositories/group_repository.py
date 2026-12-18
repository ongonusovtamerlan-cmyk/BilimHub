def get_user_groups(cursor, user_id):
    cursor.execute("""
        SELECT g.id, g.name, g.description, g.owner_id, g.created_at
        FROM groups g
        WHERE g.owner_id = %s OR EXISTS (
            SELECT 1 FROM group_members gm
            WHERE gm.group_id = g.id AND gm.user_id = %s
        )
        ORDER BY g.id DESC
    """, (user_id, user_id))
    return cursor.fetchall()


def create_group(cursor, name, description, owner_id):
    cursor.execute("""
        INSERT INTO groups (name, description, owner_id)
        VALUES (%s, %s, %s)
        RETURNING id
    """, (name, description, owner_id))
    return cursor.fetchone()[0]