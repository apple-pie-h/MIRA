"""
Custom Middleware for logging request timing and CORS.
"""

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging import logger


class ProcessTimeMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds X-Process-Time header to all HTTP responses.
    """

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = f"{process_time:.4f}s"
        logger.debug(f"{request.method} {request.url.path} processed in {process_time:.4f}s")
        return response
