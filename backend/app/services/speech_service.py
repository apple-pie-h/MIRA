"""
Voice Assistant and Speech Processing Service.
"""

from typing import Dict, Any
from app.core.logging import logger
from app.services.rag_service import get_rag_service


class SpeechService:
    """
    Service for processing voice queries and synthesizing voice-optimized legal responses.
    """

    def __init__(self):
        self.rag_service = get_rag_service()

    async def process_voice_query(self, query_text: str) -> Dict[str, Any]:
        """
        Processes voice-derived text query and prepares audio-friendly response.

        Args:
            query_text: Transcribed voice text from citizen.

        Returns:
            Dict[str, Any]: Voice answer payload containing concise text and citations.
        """
        logger.info(f"Processing speech query: {query_text}")

        chat_response = await self.rag_service.answer_query(query=query_text, top_k=3)

        # Simplify text for clear speech synthesis
        voice_friendly_text = chat_response.answer
        if len(voice_friendly_text) > 350:
            voice_friendly_text = voice_friendly_text[:350] + "... Please check BhumiSetu app for full details."

        return {
            "query_text": query_text,
            "voice_response_text": voice_friendly_text,
            "full_answer": chat_response.answer,
            "citations": [c.model_dump() for c in chat_response.citations],
            "audio_format": "text-to-speech-ready"
        }


def get_speech_service() -> SpeechService:
    """Factory dependency for SpeechService."""
    return SpeechService()
