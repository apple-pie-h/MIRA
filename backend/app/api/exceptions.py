"""
Custom exceptions and global error handlers for FastAPI.
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from app.core.logging import logger


class LegalPlatformException(Exception):
    """Custom exception class for BhumiSetu domain errors."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


async def legal_platform_exception_handler(request: Request, exc: LegalPlatformException) -> JSONResponse:
    """Exception handler for LegalPlatformException."""
    logger.warning(f"LegalPlatformException: {exc.message} (Path: {request.url.path})")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "status_code": exc.status_code}
    )


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all exception handler for unhandled errors."""
    logger.error(f"Unhandled Exception at {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "An internal server error occurred.", "details": str(exc)}
    )
