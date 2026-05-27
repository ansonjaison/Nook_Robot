from database.connection import (
    conn,
    get_cursor
)


def create_user(
    telegram_user_id,
    username,
    role="user"
):

    c = get_cursor()

    c.execute("""
    INSERT OR IGNORE INTO users (
        telegram_user_id,
        username,
        role
    )
    VALUES (?, ?, ?)
    """, (
        telegram_user_id,
        username,
        role
    ))

    conn.commit()


def remove_user(
    telegram_user_id
):

    c = get_cursor()

    c.execute("""
    DELETE FROM users
    WHERE telegram_user_id = ?
    """, (telegram_user_id,))

    conn.commit()


def get_user_by_telegram_id(
    telegram_user_id
):

    c = get_cursor()

    c.execute("""
    SELECT *
    FROM users
    WHERE telegram_user_id = ?
    """, (telegram_user_id,))

    return c.fetchone()


def get_all_users():

    c = get_cursor()

    c.execute("""
    SELECT *
    FROM users
    ORDER BY created_at DESC
    """)

    return c.fetchall()