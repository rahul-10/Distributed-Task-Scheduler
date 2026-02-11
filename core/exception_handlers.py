from fastapi import Request
from fastapi.responses import JSONResponse
from core.logging_config import get_logger

logger = get_logger("exception_handlers")

async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled API exception")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )
