import sqlite3

DB_NAME = "bot.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id INTEGER PRIMARY KEY
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            file_id TEXT
        )
    """)

    categories = [
        "طبیعت(گوشی)",
        "طبیعت(لپ تاپ،کامپیوتر)",
        "رئال(گوشی)",
        "رئال(لپ تاپ،کامپیوتر)",
        "بارسا(گوشی)",
        "بارسا(لپ تاپ،کامپیوتر)",
        "رونالدو(گوشی)",
        "رونالدو(لپ تاپ،کامپیوتر)",
        "مسی(گوشی)",
        "مسی(لپ تاپ،کامپیوتر)",
        "هری پاتر(گوشی)",
        "هری پاتر(لپ تاپ،کامپیوتر)"
    ]

    for name in categories:
        cursor.execute(
            """
            INSERT INTO categories (name)
            SELECT ?
            WHERE NOT EXISTS (
                SELECT 1 FROM categories WHERE name = ?
            )
            """,
            (name, name)
        )

    conn.commit()
    conn.close()
