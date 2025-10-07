import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

db_name = "users.db"

def open_connection():
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row
    return conn, conn.cursor()

def close_connection(conn, cursor):
    cursor.close()
    conn.close()

def create_users_table():
    conn, cursor = open_connection()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    close_connection(conn, cursor)

def register_user(username, password):
    conn, cursor = open_connection()
    hashed = generate_password_hash(password)  # хешуємо пароль, який придумав користувач
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
    conn.commit()
    close_connection(conn, cursor)

def get_user_by_username(username):
    conn, cursor = open_connection()
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    close_connection(conn, cursor)
    return user

def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)
