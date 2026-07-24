"""
Configuration management for BhumiSetu using Pydantic Settings.
"""

import os
from typing import Optional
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

    PROJECT_NAME: str = "BhumiSetu - AI Land Rights Platform"
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"

    # Qdrant configuration
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION: str = "land_act"
    QDRANT_PATH: Optional[str] = "./qdrant_db"

    # LLM configuration
    LLM_PROVIDER: str = "groq"
    GROQ_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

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

    # CORS configuration (comma-separated list of allowed origins)
    CORS_ORIGINS: str = "*"


settings = Settings()

