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


def get_group(cursor, group_id):
    cursor.execute("""
        SELECT id, name, description, owner_id
        FROM groups WHERE id = %s
    """, (group_id,))
    return cursor.fetchone()


def is_member(cursor, group_id, user_id):
    cursor.execute("""
        SELECT 1 FROM group_members
        WHERE group_id = %s AND user_id = %s
    """, (group_id, user_id))
    return cursor.fetchone() is not None


def create_invitation(cursor, group_id, inviter_id, invited_user_id, token):
    cursor.execute("""
        INSERT INTO invitations
        (group_id, inviter_id, invited_user_id, token, status, expires_at)
        VALUES (%s, %s, %s, %s, 'pending',
                CURRENT_TIMESTAMP + INTERVAL '24 hours')
        RETURNING id
    """, (group_id, inviter_id, invited_user_id, token))
    return cursor.fetchone()[0]


def get_invitation(cursor, token):
    cursor.execute("""
        SELECT id, group_id, invited_user_id, status
        FROM invitations
        WHERE token = %s AND expires_at > CURRENT_TIMESTAMP
    """, (token,))
    return cursor.fetchone()