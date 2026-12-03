"""
Legal RAG Chat API Routes.
"""

from fastapi import APIRouter, Depends
from app.api.dependencies import get_rag_service_dep
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import RAGService
from app.core.logging import logger

router = APIRouter(prefix="/chat", tags=["AI Chat & RAG"])


@router.post("/", response_model=ChatResponse)
async def chat_rag_query(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service_dep),
):
    """
    RAG-powered chat endpoint for answering legal questions grounded in Nepal's Lands Act, 2021 (1964).
    """
    logger.info("Chat query received")
    return await rag_service.run_rag_pipeline(
        query=request.query,
        history=request.history,
        top_k=request.top_k or 5,
        legal_category=request.legal_category,
        language=request.language or "en",
    )
