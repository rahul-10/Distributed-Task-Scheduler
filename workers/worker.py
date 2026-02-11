import time
from db import get_conn

def execute_task(task_id: str, duration_ms: int):
    try:
        time.sleep(duration_ms / 1000)
        with get_conn() as conn:
            conn.execute(
                "UPDATE tasks SET status='COMPLETED' WHERE id=?",
                (task_id,)
            )
    except Exception:
        with get_conn() as conn:
            conn.execute(
                "UPDATE tasks SET status='FAILED' WHERE id=?",
                (task_id,)
            )
