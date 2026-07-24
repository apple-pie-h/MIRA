"""
Main FastAPI Application Entrypoint for BhumiSetu AI Land Rights Platform.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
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
from app.services.ocr.extract import (
    configure_and_verify_tesseract,
    get_expected_tesseract_path,
    OCRAvailabilityException
)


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

    # Ensure Tesseract OCR is detected and configured
    try:
        detected, path, version = configure_and_verify_tesseract()
        if detected:
            try:
                print("✓ Tesseract Found")
                print(f"Executable: {path}")
                print(f"Version: {version}")
            except UnicodeEncodeError:
                print("[OK] Tesseract Found")
                print(f"Executable: {path}")
                print(f"Version: {version}")
            logger.info(f"Tesseract detected: version={version}, path={path}")
        else:
            try:
                print("✗ Tesseract Not Found")
                print("OCR Disabled")
            except UnicodeEncodeError:
                print("[ERR] Tesseract Not Found")
                print("OCR Disabled")
            
            expected_path = get_expected_tesseract_path()
            logger.warning(
                "WARNING: Tesseract executable not found.\n\n"
                f"Expected path:\n{expected_path}\n\n"
                "OCR endpoints will be unavailable."
            )
    except Exception as t_err:
        logger.error(f"Error validating Tesseract during startup: {t_err}")

    # Ensure Groq is detected and configured
    try:
        from app.services.llm_service import verify_groq_installation
        await verify_groq_installation()
    except Exception as g_err:
        logger.error(f"Error validating Groq during startup: {g_err}")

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
origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom performance middleware
app.add_middleware(ProcessTimeMiddleware)

# Exception handlers
async def ocr_availability_exception_handler(request: Request, exc: OCRAvailabilityException) -> JSONResponse:
    """Exception handler for OCRAvailabilityException."""
    content = {
        "error": "OCR unavailable",
        "reason": exc.reason,
        "solution": exc.solution
    }
    if settings.ENVIRONMENT == "development" or settings.LOG_LEVEL == "DEBUG":
        content["debug_info"] = {
            "searched_locations": exc.searched_locations
        }
    return JSONResponse(
        status_code=exc.status_code,
        content=content
    )

app.add_exception_handler(OCRAvailabilityException, ocr_availability_exception_handler)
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


@app.get("/health/llm", tags=["Health Check"])
async def health_llm():
    """
    Health check endpoint specifically for the configured LLM provider.
    """
    from app.services.llm_service import get_llm_service
    llm_service = get_llm_service()
    
    if not llm_service.provider:
        return {
            "provider": "groq",
            "status": "fallback"
        }
        
    try:
        await llm_service.provider.generate(
            system_prompt="System",
            user_prompt="Reply only with OK.",
            raise_on_error=True
        )
        return {
            "provider": "groq",
            "model": llm_service.model,
            "status": "connected"
        }
    except Exception:
        return {
            "provider": "groq",
            "status": "fallback"
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
