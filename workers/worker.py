import time
from repository.task_repository import TaskRepository
from core.logging_config import get_logger
from models.task import TaskStatus

logger = get_logger(__name__)


def execute_task(task_id: str, duration_ms: int) -> None:
    start_time = time.monotonic()

    logger.info("Task execution started", extra={"task_id": task_id})

    try:
        if duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")

        # Simulate work
        time.sleep(duration_ms / 1000)

        TaskRepository.update_status(task_id, TaskStatus.COMPLETED)

        elapsed = round(time.monotonic() - start_time, 3)
        logger.info(
            "Task execution completed",
            extra={"task_id": task_id, "duration_seconds": elapsed}
        )

    except Exception as exc:
        elapsed = round(time.monotonic() - start_time, 3)

        logger.exception(
            "Task execution failed",
            extra={
                "task_id": task_id,
                "duration_seconds": elapsed,
                "error": str(exc),
            }
        )

        try:
            TaskRepository.update_status(task_id, TaskStatus.FAILED)
        except Exception:
            logger.exception(
                "Failed to update task status after execution failure",
                extra={"task_id": task_id}
            )
