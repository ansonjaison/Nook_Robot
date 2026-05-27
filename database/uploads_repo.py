from database.connection import (
    conn,
    get_cursor
)


def create_upload(
    user_id,
    channel_id,
    caption,
    file_type,
    telegram_message_id,
    media_group_id=None
):

    c = get_cursor()

    c.execute("""
    INSERT INTO uploads (
        user_id,
        channel_id,
        caption,
        file_type,
        telegram_message_id,
        media_group_id
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        channel_id,
        caption,
        file_type,
        telegram_message_id,
        media_group_id
    ))

    conn.commit()

    return c.lastrowid


def add_upload_file(
    upload_id,
    filename,
    telegram_file_id,
    mime_type,
    file_size
):

    c = get_cursor()

    c.execute("""
    INSERT INTO upload_files (
        upload_id,
        filename,
        telegram_file_id,
        mime_type,
        file_size
    )
    VALUES (?, ?, ?, ?, ?)
    """, (
        upload_id,
        filename,
        telegram_file_id,
        mime_type,
        file_size
    ))

    conn.commit()


def get_upload_by_id(upload_id):
    """
    Return a single upload row joined with channel and file info.
    Used by the delete callback and info card rendering.
    """

    c = get_cursor()

    c.execute("""
    SELECT
        uploads.id,
        uploads.user_id,
        uploads.caption,
        uploads.file_type,
        uploads.telegram_message_id,
        uploads.created_at,
        channels.telegram_channel_id,
        channels.name AS channel_name,
        upload_files.filename,
        upload_files.file_size
    FROM uploads

    JOIN channels
    ON uploads.channel_id = channels.id

    LEFT JOIN upload_files
    ON uploads.id = upload_files.upload_id

    WHERE uploads.id = ?

    LIMIT 1
    """, (upload_id,))

    return c.fetchone()


def delete_upload(upload_id):
    """
    Delete an upload and all associated data (tags, files, upload row).
    Returns the deleted upload's telegram_message_id and
    telegram_channel_id for archive channel cleanup.
    """

    # Fetch archive info before deletion
    upload = get_upload_by_id(upload_id)

    c = get_cursor()

    c.execute(
        "DELETE FROM tags WHERE upload_id = ?",
        (upload_id,)
    )

    c.execute(
        "DELETE FROM upload_files WHERE upload_id = ?",
        (upload_id,)
    )

    c.execute(
        "DELETE FROM uploads WHERE id = ?",
        (upload_id,)
    )

    conn.commit()

    return upload  # caller uses this to attempt archive channel message deletion


def update_upload_caption(upload_id: int, new_caption: str) -> bool:
    """
    Update the caption of an existing upload.
    Returns True if a row was modified, False if not found.
    """
    c = get_cursor()
    c.execute(
        "UPDATE uploads SET caption = ? WHERE id = ?",
        (new_caption, upload_id)
    )
    conn.commit()
    return c.rowcount > 0


def get_upload_by_channel_message_id(
    telegram_channel_id: int,
    telegram_message_id: int
):
    """
    Look up an upload by the Telegram channel + message ID of the
    archived file.  Used when the user swipes to reply to a file
    message and then runs /delete or /edit.
    """
    c = get_cursor()
    c.execute("""
    SELECT
        uploads.id,
        uploads.user_id,
        uploads.caption,
        uploads.file_type,
        uploads.telegram_message_id,
        uploads.created_at,
        channels.telegram_channel_id,
        channels.name AS channel_name,
        upload_files.filename,
        upload_files.file_size
    FROM uploads

    JOIN channels
    ON uploads.channel_id = channels.id

    LEFT JOIN upload_files
    ON uploads.id = upload_files.upload_id

    WHERE
        channels.telegram_channel_id = ?
        AND uploads.telegram_message_id = ?

    LIMIT 1
    """, (telegram_channel_id, telegram_message_id))

    return c.fetchone()


def get_upload_by_file_id(telegram_file_id: str):
    """
    Look up an upload by the file_id of one of its stored files.
    Used when the user replies to the copied media message in the bot
    chat (copy_message strips forward headers, so file_id is the only
    reliable link back to the archived record).
    """
    c = get_cursor()
    c.execute("""
    SELECT
        uploads.id,
        uploads.user_id,
        uploads.caption,
        uploads.file_type,
        uploads.telegram_message_id,
        uploads.created_at,
        channels.telegram_channel_id,
        channels.name AS channel_name,
        upload_files.filename,
        upload_files.file_size
    FROM upload_files

    JOIN uploads
    ON upload_files.upload_id = uploads.id

    JOIN channels
    ON uploads.channel_id = channels.id

    WHERE upload_files.telegram_file_id = ?

    LIMIT 1
    """, (telegram_file_id,))

    return c.fetchone()


def get_recent_uploads(user_id, limit=5):
    """Return the most recent uploads visible to this user."""

    c = get_cursor()

    c.execute("""
    SELECT
        uploads.id,
        uploads.user_id,
        uploads.telegram_message_id,
        channels.telegram_channel_id,
        uploads.caption,
        uploads.file_type,
        uploads.created_at,
        channels.name AS channel_name,
        upload_files.filename
    FROM uploads

    JOIN channels
    ON uploads.channel_id = channels.id

    LEFT JOIN upload_files
    ON uploads.id = upload_files.upload_id

    WHERE
        channels.visibility = 'shared'
        OR uploads.user_id = ?

    ORDER BY uploads.created_at DESC

    LIMIT ?
    """, (user_id, limit))

    return c.fetchall()


def search_user_uploads(
    user_id,
    query,
    limit=10,
    offset=0,
    file_type=None,
    channel_name=None,
    date_from=None,
    date_to=None,
    sort="newest",
    owner_filter=None
):
    """
    Dynamic search with optional filters.
    Returns rows including user_id and upload id for delete/info cards.
    """

    conditions = []
    params = []

    if owner_filter == "mine":
        conditions.append("uploads.user_id = ?")
        params.append(user_id)
    elif owner_filter == "shared":
        conditions.append("channels.visibility = 'shared'")
    else:
        conditions.append(
            "(channels.visibility = 'shared' OR uploads.user_id = ?)"
        )
        params.append(user_id)

    if query:
        conditions.append(
            "(upload_files.filename LIKE ? OR uploads.caption LIKE ?)"
        )
        wildcard = f"%{query}%"
        params.extend([wildcard, wildcard])

    if file_type:
        conditions.append("uploads.file_type = ?")
        params.append(file_type)

    if channel_name:
        conditions.append("LOWER(channels.name) LIKE ?")
        params.append(f"%{channel_name.lower()}%")

    if date_from:
        conditions.append("DATE(uploads.created_at) >= ?")
        params.append(date_from)

    if date_to:
        conditions.append("DATE(uploads.created_at) <= ?")
        params.append(date_to)

    order_map = {
        "newest": "uploads.created_at DESC",
        "oldest": "uploads.created_at ASC",
        "largest": "upload_files.file_size DESC",
    }
    order_by = order_map.get(sort, "uploads.created_at DESC")

    where_clause = (
        " AND ".join(conditions)
        if conditions
        else "1=1"
    )

    sql = f"""
    SELECT
        uploads.id,
        uploads.user_id,
        uploads.caption,
        uploads.file_type,
        uploads.telegram_message_id,
        uploads.created_at,
        channels.telegram_channel_id,
        channels.visibility,
        channels.name AS channel_name,
        upload_files.filename,
        upload_files.file_size
    FROM uploads

    JOIN channels
    ON uploads.channel_id = channels.id

    JOIN upload_files
    ON uploads.id = upload_files.upload_id

    WHERE {where_clause}

    ORDER BY {order_by}

    LIMIT ? OFFSET ?
    """

    params.extend([limit, offset])

    c = get_cursor()
    c.execute(sql, params)

    return c.fetchall()