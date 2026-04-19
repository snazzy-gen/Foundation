import sqlite3
import os
from pathlib import Path

DB_PATH = Path("volumes/data/app.db")

def get_connection():
    if not DB_PATH.parent.exists():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    
    # 🔹 Set WAL mode for better concurrency (FOUNDATION SPEC)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    
    return conn

def init_db():
    conn = get_connection()
    try:
        # 🔹 Manual migration logic (FOUNDATION pattern)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    finally:
        conn.close()

def create_user(email, password_hash):
    conn = get_connection()
    try:
        # 🔹 Always use parameterized queries (SECURITY FIRST)
        conn.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)", 
            (email, password_hash)
        )
        conn.commit()
    finally:
        conn.close()

def get_user_by_email(email):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
