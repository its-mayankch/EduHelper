"""Small, persistent relational store. Student data is scoped by account."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

def uid():
    return uuid4().hex

def dumps(x):
    return json.dumps(x, ensure_ascii=False)

def loads(x):
    return json.loads(x)

@contextmanager
def connection():
    path = Path(os.getenv("EDUHELPER_DB", "data/eduhelper.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init():
    with connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS accounts (
            student_id TEXT PRIMARY KEY REFERENCES students(id),
            name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS auth_sessions (
            id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES accounts(student_id),
            expires_at INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_auth_expiry ON auth_sessions(expires_at);
        CREATE TABLE IF NOT EXISTS app_settings (
            key TEXT PRIMARY KEY, value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS auth_throttle (
            bucket TEXT PRIMARY KEY, window_start INTEGER NOT NULL, attempts INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS subjects (
            id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
            name TEXT NOT NULL, level TEXT DEFAULT 'Unassessed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
            subject_id TEXT REFERENCES subjects(id), name TEXT NOT NULL,
            pages INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            page INTEGER NOT NULL, content TEXT NOT NULL, embedding TEXT
        );
        CREATE TABLE IF NOT EXISTS quizzes (
            id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
            subject_id TEXT NOT NULL REFERENCES subjects(id), questions TEXT NOT NULL,
            kind TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS attempts (
            id TEXT PRIMARY KEY, student_id TEXT NOT NULL REFERENCES students(id),
            subject_id TEXT NOT NULL REFERENCES subjects(id),
            quiz_id TEXT NOT NULL REFERENCES quizzes(id), score INTEGER NOT NULL,
            answers TEXT NOT NULL, breakdown TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(student_id, quiz_id)
        );
        CREATE TABLE IF NOT EXISTS topics (
            id TEXT PRIMARY KEY, subject_id TEXT NOT NULL REFERENCES subjects(id),
            title TEXT NOT NULL, description TEXT NOT NULL, position INTEGER NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0, mastery INTEGER,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student_id TEXT NOT NULL REFERENCES students(id),
            subject_id TEXT NOT NULL REFERENCES subjects(id), role TEXT NOT NULL,
            content TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(document_id);
        CREATE INDEX IF NOT EXISTS idx_subject_owner ON subjects(student_id);
        """)
