import threading
import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI

from db import init_db, reset_running_tasks
from scheduler.scheduler import scheduler_loop
from router.task_router import router as task_router
from core.exception_handlers import unhandled_exception_handler
from core.logging_config import get_logger
from core.config import APP_HOST, APP_PORT

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup initiated")

    init_db()
    reset_running_tasks()

    threading.Thread(
        target=scheduler_loop,
        daemon=True
    ).start()

    logger.info("Scheduler started")

    yield

    logger.info("Application shutdown complete")


app = FastAPI(
    title="Distributed Task Scheduler",
    lifespan=lifespan
)

app.include_router(task_router, prefix="/tasks")
app.add_exception_handler(Exception, unhandled_exception_handler)


if __name__ == "__main__":
    print('APP_PORT:', APP_PORT)
    uvicorn.run(
        "main:app",
        host=APP_HOST,
        port=APP_PORT,
        reload=True
    )
