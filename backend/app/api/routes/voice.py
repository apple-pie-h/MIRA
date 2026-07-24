"""
Voice Assistant API Routes.
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, Body
from app.api.dependencies import get_speech_service_dep
from app.services.speech_service import SpeechService

router = APIRouter(prefix="/voice", tags=["Voice Assistant"])


@router.post("/query")
async def voice_assistant_query(
    query_text: str = Body(..., embed=True, description="Transcribed speech query text"),
    speech_service: SpeechService = Depends(get_speech_service_dep)
) -> Dict[str, Any]:
    """
    Processes speech-to-text queries and returns concise voice-synthesizable responses with legal citations.
    """
    result = await speech_service.process_voice_query(query_text)
    return result
