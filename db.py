import sqlite3
from contextlib import contextmanager

DB_FILE = "tasks.db"

@contextmanager
def db_session():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with db_session() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            duration_ms INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS dependencies (
            task_id TEXT,
            depends_on TEXT,
            PRIMARY KEY (task_id, depends_on)
        )
        """)

def reset_running_tasks():
    with db_session() as conn:
        conn.execute("""
        UPDATE tasks
        SET status='QUEUED'
        WHERE status='RUNNING'
        """)
