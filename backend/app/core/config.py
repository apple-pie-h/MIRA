"""
Configuration management for MIRA using Pydantic Settings.
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from app.core.constants import EMBEDDING_MODEL


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    PROJECT_NAME: str = "MIRA - Making Information Readable & Accessible"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # Qdrant Cloud configuration
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION: str = "land_act"

    # LLM configuration
    LLM_PROVIDER: str = "groq"
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: Optional[str] = None

    # Embedding configuration
    EMBEDDING_MODEL_NAME: str = EMBEDDING_MODEL

    # Database configuration
    POSTGRES_USER: str = "mira_user"
    POSTGRES_PASSWORD: Optional[str] = None
    POSTGRES_DB: str = "mira_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+asyncpg://localhost:5432/mira_db"

    # Path configuration
    PDF_PATH: str = "knowledge_base/raw/LandAct.pdf"
    PROCESSED_DATA_DIR: str = "knowledge_base/processed"

    # OCR configuration
    TESSERACT_PATH: Optional[str] = None
    OCR_LANGUAGES: str = "eng"

    # CORS configuration (comma-separated list of allowed origins, plus optional regex for preview domains)
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    CORS_ORIGIN_REGEX: Optional[str] = None

    @property
    def effective_groq_model(self) -> Optional[str]:
        """Returns the configured Groq model, if one was explicitly supplied."""
        return self.GROQ_MODEL.strip() if self.GROQ_MODEL and self.GROQ_MODEL.strip() else None

    def get_cors_origins(self) -> List[str]:
        """
        Parses comma-separated CORS_ORIGINS into a clean list without trailing slashes.
        Never permits unrestricted '*' in production; falls back to local dev origins in development.
        """
        origins = []
        for origin in self.CORS_ORIGINS.split(","):
            cleaned = origin.strip().rstrip("/")
            if cleaned and cleaned != "*":
                origins.append(cleaned)
        if not origins and self.ENVIRONMENT.strip().lower() != "production":
            return ["http://localhost:5173", "http://127.0.0.1:5173"]
        return origins

    def production_configuration_errors(self) -> List[str]:
        """Reports missing or inconsistent production settings without exposing secrets."""
        if self.ENVIRONMENT.strip().lower() != "production":
            return []

        errors = []
        if not self.GROQ_API_KEY or "your_groq" in self.GROQ_API_KEY.lower() or "placeholder" in self.GROQ_API_KEY.lower():
            errors.append("GROQ_API_KEY is missing or still has a placeholder value.")
        if not self.effective_groq_model:
            errors.append("GROQ_MODEL is not configured.")
        if self.LLM_PROVIDER.strip().lower() != "groq":
            errors.append("LLM_PROVIDER must be 'groq'.")
        if not self.QDRANT_URL or "your-qdrant" in self.QDRANT_URL.lower():
            errors.append("QDRANT_URL is missing or still has a placeholder value.")
        elif not self.QDRANT_URL.strip().startswith("https://"):
            errors.append("QDRANT_URL must use HTTPS for the Qdrant Cloud connection.")
        if not self.QDRANT_API_KEY or "your-qdrant" in self.QDRANT_API_KEY.lower():
            errors.append("QDRANT_API_KEY is missing or still has a placeholder value.")
        if not self.QDRANT_COLLECTION.strip():
            errors.append("QDRANT_COLLECTION must not be empty.")
        if self.EMBEDDING_MODEL_NAME != EMBEDDING_MODEL:
            errors.append(f"EMBEDDING_MODEL_NAME must be '{EMBEDDING_MODEL}' for the indexed vectors.")

        origins = self.get_cors_origins()
        if not origins or any(not origin.startswith("https://") for origin in origins):
            errors.append("CORS_ORIGINS must include the HTTPS production frontend origin.")
        if "*" in self.CORS_ORIGINS:
            errors.append("CORS_ORIGINS must not contain a wildcard.")

        return errors


settings = Settings()
