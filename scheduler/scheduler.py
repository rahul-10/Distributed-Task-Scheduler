import time
from concurrent.futures import ThreadPoolExecutor
from db import get_conn
from worker import execute_task

MAX_CONCURRENT_TASKS = 3
executor = ThreadPoolExecutor(max_workers=MAX_CONCURRENT_TASKS)

def scheduler_loop():
    while True:
        with get_conn() as conn:
            running = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status='RUNNING'"
            ).fetchone()[0]

            available = MAX_CONCURRENT_TASKS - running
            if available <= 0:
                time.sleep(0.5)
                continue

            rows = conn.execute("""
                SELECT t.id, t.duration_ms
                FROM tasks t
                WHERE t.status='QUEUED'
                AND NOT EXISTS (
                    SELECT 1 FROM dependencies d
                    JOIN tasks dep ON dep.id = d.depends_on
                    WHERE d.task_id = t.id AND dep.status != 'COMPLETED'
                )
                LIMIT ?
            """, (available,)).fetchall()

            for row in rows:
                updated = conn.execute("""
                    UPDATE tasks
                    SET status='RUNNING'
                    WHERE id=? AND status='QUEUED'
                """, (row["id"],)).rowcount

                if updated == 1:
                    executor.submit(
                        execute_task,
                        row["id"],
                        row["duration_ms"]
                    )

        time.sleep(0.5)
