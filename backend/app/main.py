"""
Main FastAPI Application Entrypoint for BhumiSetu AI Land Rights Platform.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import logger
from app.api.router import api_router
from app.api.middleware import ProcessTimeMiddleware
from app.api.exceptions import (
    LegalPlatformException,
    legal_platform_exception_handler,
    global_exception_handler
)
from app.database.postgres import init_db
from app.database.qdrant import ensure_collection_exists


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown events lifecycle.
    """
    logger.info(f"Starting {settings.PROJECT_NAME} [{settings.ENVIRONMENT}]")

    # Initialize Postgres DB tables if available
    await init_db()

    # Ensure Qdrant collection is prepared
    try:
        ensure_collection_exists()
    except Exception as e:
        logger.warning(f"Qdrant startup check warning: {e}")

    yield

    logger.info(f"Shutting down {settings.PROJECT_NAME}")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-powered legal platform for Nepal's Lands Act, 2021 (1964) with RAG, OCR, semantic search, and legal advisor.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom performance middleware
app.add_middleware(ProcessTimeMiddleware)

# Exception handlers
app.add_exception_handler(LegalPlatformException, legal_platform_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# Include main API router
app.include_router(api_router)


@app.get("/", tags=["Health Check"])
async def root_health_check():
    """
    Root health check endpoint.
    """
    return {
        "status": "online",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
