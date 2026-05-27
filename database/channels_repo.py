import sqlite3

from database.connection import (
    conn,
    get_cursor
)


def create_channel(
    name,
    telegram_channel_id,
    channel_type,
    visibility,
    owner_user_id=None,
    created_by_admin=0
):
    """
    Insert a channel record.
    Returns (True, None) on success,
            (False, "already_registered") on duplicate telegram_channel_id.
    """
    c = get_cursor()

    try:
        c.execute("""
        INSERT INTO channels (
            name,
            telegram_channel_id,
            channel_type,
            visibility,
            owner_user_id,
            created_by_admin
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name,
            telegram_channel_id,
            channel_type,
            visibility,
            owner_user_id,
            created_by_admin
        ))

        conn.commit()
        return True, None

    except sqlite3.IntegrityError:
        return False, "already_registered"


def get_available_channels(user_id):

    c = get_cursor()

    c.execute("""
    SELECT *
    FROM channels

    WHERE
        visibility = 'shared'
        OR owner_user_id = ?

    ORDER BY name ASC
    """, (user_id,))

    return c.fetchall()


def get_channel_by_id(channel_id):

    c = get_cursor()

    c.execute("""
    SELECT *
    FROM channels
    WHERE id = ?
    """, (channel_id,))

    return c.fetchone()