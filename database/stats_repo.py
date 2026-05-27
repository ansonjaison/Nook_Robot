from database.connection import get_cursor


def get_total_uploads():

    c = get_cursor()

    c.execute("""
    SELECT COUNT(*)
    FROM uploads
    """)

    return c.fetchone()[0]


def get_total_users():

    c = get_cursor()

    c.execute("""
    SELECT COUNT(*)
    FROM users
    """)

    return c.fetchone()[0]


def get_total_channels():

    c = get_cursor()

    c.execute("""
    SELECT COUNT(*)
    FROM channels
    """)

    return c.fetchone()[0]


def get_total_file_size():
    """Return total bytes stored across all upload_files."""

    c = get_cursor()

    c.execute("""
    SELECT COALESCE(SUM(file_size), 0)
    FROM upload_files
    """)

    return c.fetchone()[0]