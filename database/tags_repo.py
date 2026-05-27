from database.connection import (
    conn,
    get_cursor
)


def extract_tags_from_caption(caption):
    """Extract #hashtag words from a caption string."""

    if not caption:
        return []

    return [
        word.lower()
        for word in caption.split()
        if word.startswith("#") and len(word) > 1
    ]


def create_tags(upload_id, tags):
    """
    Bulk-insert tags for an upload.
    Uses INSERT OR IGNORE to skip duplicates silently.
    """

    if not tags:
        return

    c = get_cursor()

    for tag in tags:
        c.execute("""
        INSERT OR IGNORE INTO tags (upload_id, tag)
        VALUES (?, ?)
        """, (upload_id, tag.lower()))

    conn.commit()


def add_tag(upload_id, tag):
    """
    Add a single tag to an upload.
    Uses INSERT OR IGNORE — safe to call with an existing tag.
    """

    c = get_cursor()

    c.execute("""
    INSERT OR IGNORE INTO tags (upload_id, tag)
    VALUES (?, ?)
    """, (upload_id, tag.lower()))

    conn.commit()


def get_tags_for_upload(upload_id):
    """Return all tags for a given upload."""

    c = get_cursor()

    c.execute("""
    SELECT tag
    FROM tags
    WHERE upload_id = ?
    ORDER BY tag ASC
    """, (upload_id,))

    return [row["tag"] for row in c.fetchall()]


def search_by_tag(user_id, tag):
    """Return uploads matching a tag that are visible to user_id."""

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
        upload_files.filename
    FROM tags

    JOIN uploads
    ON tags.upload_id = uploads.id

    JOIN channels
    ON uploads.channel_id = channels.id

    JOIN upload_files
    ON uploads.id = upload_files.upload_id

    WHERE
        LOWER(tags.tag) = ?
        AND (
            channels.visibility = 'shared'
            OR uploads.user_id = ?
        )

    ORDER BY uploads.created_at DESC
    """, (tag.lower(), user_id))

    return c.fetchall()
