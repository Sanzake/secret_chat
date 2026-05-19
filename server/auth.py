import os
import string
import sqlite3
import hashlib
import uuid
from config import DB_PATH


# Validation
def is_valid_nickname(nickname):
    allowed = string.ascii_letters + string.digits + "_"
    return all(char in allowed for char in nickname) and 2 < len(nickname) < 15


def is_nickname_taken(nickname):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT 1 FROM users WHERE nickname = ?", [nickname])
        result = cursor.fetchone()
        return result is not None
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return True
    finally:
        conn.close()


def is_valid_password(password):
    allowed = string.ascii_letters + string.digits + "_%!*"

    is_length_ok = 4 <= len(password) <= 32
    all_chars_allowed = all(char in allowed for char in password)

    return is_length_ok and all_chars_allowed


# Hashing password
def hash_password(password):
    salt = os.urandom(16).hex()
    raw_str = salt + password
    hashed = hashlib.sha256(raw_str.encode()).hexdigest()
    return hashed, salt


# Database
def initialize_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            nickname TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def register_user(nickname, password):
    user_id = uuid.uuid4().hex
    password_hash, salt = hash_password(password)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (id, nickname, password_hash, salt) VALUES (?, ?, ?, ?)",
            (user_id, nickname, password_hash, salt),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login_user(nickname, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT password_hash, salt FROM users WHERE nickname = ?", [nickname]
        )
        row = cursor.fetchone()
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False, "Database error!"
    finally:
        conn.close()

    if not row:
        return False, "Invalid nickname!"

    password_hash, salt = row
    salted_password = salt + password
    if hashlib.sha256(salted_password.encode()).hexdigest() == password_hash:
        return True, "Successful login!"
    else:
        return False, "Invalid password!"
