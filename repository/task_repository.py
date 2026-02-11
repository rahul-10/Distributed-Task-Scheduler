from typing import List, Optional
from db import db_session
from models.task import TaskStatus


class TaskRepository:

    @staticmethod
    def exists(task_id: str) -> bool:
        with db_session() as conn:
            row = conn.execute(
                "SELECT 1 FROM tasks WHERE id=?",
                (task_id,)
            ).fetchone()
            return row is not None

    @staticmethod
    def get(task_id: str) -> Optional[dict]:
        with db_session() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id=?",
                (task_id,)
            ).fetchone()
            return dict(row) if row else None

    @staticmethod
    def list_all() -> List[dict]:
        with db_session() as conn:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY created_at ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def count_by_status(status: TaskStatus) -> int:
        with db_session() as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status=?",
                (status.value,)
            ).fetchone()[0]

    @staticmethod
    def create(task) -> None:
        with db_session() as conn:
            conn.execute(
                "INSERT INTO tasks (id, duration_ms, status) VALUES (?, ?, ?)",
                (task.id, task.duration_ms, TaskStatus.QUEUED.value)
            )

            if task.dependencies:
                conn.executemany(
                    "INSERT INTO dependencies (task_id, depends_on) VALUES (?, ?)",
                    [(task.id, dep) for dep in task.dependencies]
                )


    @staticmethod
    def fetch_runnable(limit: int) -> List[dict]:
        with db_session() as conn:
            rows = conn.execute("""
                SELECT t.id, t.duration_ms
                FROM tasks t
                WHERE t.status=?
                AND NOT EXISTS (
                    SELECT 1
                    FROM dependencies d
                    JOIN tasks dep ON dep.id = d.depends_on
                    WHERE d.task_id = t.id
                      AND dep.status != ?
                )
                ORDER BY t.created_at ASC
                LIMIT ?
            """, (
                TaskStatus.QUEUED.value,
                TaskStatus.COMPLETED.value,
                limit
            )).fetchall()

            return [dict(r) for r in rows]

    @staticmethod
    def claim_task(task_id: str) -> bool:
        """
        Atomically move QUEUED -> RUNNING.
        Prevents duplicate execution.
        """
        with db_session() as conn:
            updated = conn.execute("""
                UPDATE tasks
                SET status=?
                WHERE id=? AND status=?
            """, (
                TaskStatus.RUNNING.value,
                task_id,
                TaskStatus.QUEUED.value
            )).rowcount

            return updated == 1

    @staticmethod
    def update_status(task_id: str, status: TaskStatus) -> None:
        with db_session() as conn:
            conn.execute(
                "UPDATE tasks SET status=? WHERE id=?",
                (status.value, task_id)
            )

    @staticmethod
    def reset_in_progress() -> None:
        """
        Used for crash recovery.
        """
        with db_session() as conn:
            conn.execute(
                "UPDATE tasks SET status=? WHERE status=?",
                (
                    TaskStatus.QUEUED.value,
                    TaskStatus.RUNNING.value
                )
            )
