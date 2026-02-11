import time
from concurrent.futures import ThreadPoolExecutor

from models.task import TaskStatus
from repository.task_repository import TaskRepository
from workers.worker import execute_task
from core.config import MAX_CONCURRENT_TASKS, SCHEDULER_POLL_INTERVAL
from core.logging_config import get_logger

logger = get_logger("scheduler")

executor = ThreadPoolExecutor(max_workers=MAX_CONCURRENT_TASKS)

def  scheduler_loop():
    logger.info("Scheduler started")
    while True:
        try:
            running = TaskRepository.count_by_status(status=TaskStatus.RUNNING)
            available = MAX_CONCURRENT_TASKS - running

            if available > 0:
                tasks = TaskRepository.fetch_runnable(limit=available)
                for task in tasks:
                    if TaskRepository.claim_task(task_id=task["id"]):
                        logger.info(f"Task claimed: {task['id']}")
                        executor.submit(
                            execute_task,
                            task["id"],
                            task["duration_ms"]
                        )

            time.sleep(SCHEDULER_POLL_INTERVAL)
        except Exception as e:
            logger.exception("Scheduler loop error")