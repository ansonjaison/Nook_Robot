from database.connection import (
    conn,
    get_cursor
)


def initialize_database():

    c = get_cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_user_id INTEGER UNIQUE,
        username TEXT,
        role TEXT DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS channels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        telegram_channel_id INTEGER UNIQUE,
        channel_type TEXT,
        visibility TEXT,
        owner_user_id INTEGER,
        created_by_admin INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS uploads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        channel_id INTEGER,
        caption TEXT,
        file_type TEXT,
        telegram_message_id INTEGER,
        media_group_id TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS upload_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        upload_id INTEGER,
        filename TEXT,
        telegram_file_id TEXT,
        mime_type TEXT,
        file_size INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS tags (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        upload_id INTEGER,
        tag TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (upload_id) REFERENCES uploads(id)
    )
    """)

    # Enforce tag uniqueness per upload (safe to run on existing DBs)
    c.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_tags_unique
    ON tags(upload_id, tag)
    """)

    conn.commit()