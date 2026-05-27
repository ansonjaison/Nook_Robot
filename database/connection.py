import sqlite3

DATABASE_NAME = "storage.db"

conn = sqlite3.connect(
    DATABASE_NAME,
    check_same_thread=False
)

conn.row_factory = sqlite3.Row


def get_cursor():
    return conn.cursor()