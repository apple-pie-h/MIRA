"""
API Router for the Ask core legal RAG endpoint.
Uses the same unified RAGService pipeline as /api/v1/chat/.
"""

import os
from fastapi import APIRouter, Depends
from app.api.dependencies import get_rag_service_dep
from app.schemas.chat import AskRequest, AskResponse
from app.services.rag_service import RAGService
from app.core.logging import logger

router = APIRouter(tags=["Ask"])


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    rag_service: RAGService = Depends(get_rag_service_dep),
):
    """
    RAG-grounded question answering for Lands Act queries.
    """
    logger.info("Ask query received")
    result = await rag_service.run_rag_pipeline(
        query=request.query,
        history=request.history,
        top_k=request.top_k or 5,
        legal_category=request.legal_category,
        language=request.language or "en",
    )
    payload = result.model_dump()
    if os.getenv("DEBUG", "false").lower() != "true":
        payload["debug_info"] = None
    return AskResponse(**payload)
