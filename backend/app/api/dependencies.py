"""
FastAPI dependency injection module for services and database.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.postgres import get_db
from app.services.rag_service import get_rag_service, RAGService
from app.services.legal_service import get_legal_service, LegalService
from app.services.citation_service import get_citation_service, CitationService
from app.services.ocr_service import get_ocr_service, OCRService
from app.services.roadmap_service import get_roadmap_service, RoadmapService
from app.services.advisor_service import get_advisor_service, AdvisorService
from app.services.speech_service import get_speech_service, SpeechService


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for async database session."""
    async for session in get_db():
        yield session


def get_rag_service_dep() -> RAGService:
    """Dependency for RAGService."""
    return get_rag_service()


def get_legal_service_dep() -> LegalService:
    """Dependency for LegalService."""
    return get_legal_service()


def get_citation_service_dep() -> CitationService:
    """Dependency for CitationService."""
    return get_citation_service()


def get_ocr_service_dep() -> OCRService:
    """Dependency for OCRService."""
    return get_ocr_service()


def get_roadmap_service_dep() -> RoadmapService:
    """Dependency for RoadmapService."""
    return get_roadmap_service()


def get_advisor_service_dep() -> AdvisorService:
    """Dependency for AdvisorService."""
    return get_advisor_service()


def get_speech_service_dep() -> SpeechService:
    """Dependency for SpeechService."""
    return get_speech_service()
