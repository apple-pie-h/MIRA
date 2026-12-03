"""
Configuration management for BhumiSetu using Pydantic Settings.
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    PROJECT_NAME: str = "MIRA - AI Legal Information Platform"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # Qdrant Cloud configuration
    QDRANT_URL: Optional[str] = None
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION: str = "land_act"

    # LLM configuration
    LLM_PROVIDER: str = "groq"
    GROQ_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    LLM_MODEL: Optional[str] = None

    # Embedding configuration
    EMBEDDING_MODEL_NAME: str = "BAAI/bge-small-en-v1.5"

    # Database configuration
    POSTGRES_USER: str = "bhumisetu"
    POSTGRES_PASSWORD: str = "bhumisetupassword"
    POSTGRES_DB: str = "bhumisetu_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+asyncpg://bhumisetu:bhumisetupassword@localhost:5432/bhumisetu_db"

    # Path configuration
    PDF_PATH: str = "knowledge_base/raw/LandAct.pdf"
    PROCESSED_DATA_DIR: str = "knowledge_base/processed"

    # OCR configuration
    TESSERACT_PATH: Optional[str] = None

    # CORS configuration (comma-separated list of allowed origins, plus optional regex for preview domains)
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    CORS_ORIGIN_REGEX: Optional[str] = None

    @property
    def effective_groq_model(self) -> str:
        """Returns configured Groq model name, honoring LLM_MODEL if GROQ_MODEL is left at default."""
        if self.LLM_MODEL and self.GROQ_MODEL == "llama-3.3-70b-versatile":
            return self.LLM_MODEL
        return self.GROQ_MODEL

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


settings = Settings()

