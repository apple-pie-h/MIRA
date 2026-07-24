"""
LLM Generation Service providing Gemini / OpenAI integration with legal fallback response generator.
"""

import os
import json
import httpx
from typing import Optional, Dict, Any
from app.core.config import settings
from app.core.logging import logger


class LLMService:
    """
    Service for generating natural language responses using LLMs or robust context-backed fallback.
    """

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        self.model = settings.LLM_MODEL

    async def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generates text using Google Gemini REST API if key is present, otherwise returns structured rule-based context synthesis.

        Args:
            system_prompt: Core system prompt instructions.
            user_prompt: User input prompt with context.

        Returns:
            str: Generated natural language response.
        """
        if self.api_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
                headers = {"Content-Type": "application/json"}
                payload = {
                    "contents": [
                        {
                            "role": "user",
                            "parts": [{"text": f"{system_prompt}\n\nUser Question:\n{user_prompt}"}]
                        }
                    ]
                }

                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(url, json=payload, headers=headers)
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if candidates and "content" in candidates[0]:
                            parts = candidates[0]["content"].get("parts", [])
                            if parts:
                                return parts[0].get("text", "")
            except Exception as e:
                logger.error(f"Gemini API request failed: {e}. Falling back to structured synthesis.")

        # Deterministic / rule-based context synthesis fallback
        logger.info("Using deterministic context-grounded response generator.")
        return self._synthesize_fallback(system_prompt, user_prompt)

    def _synthesize_fallback(self, system_prompt: str, user_prompt: str) -> str:
        """
        Provides faithful synthesis directly from legal context sections when external API key is unconfigured.
        """
        if "Context" in user_prompt or "Original Legal Text" in user_prompt:
            lines = user_prompt.split("\n")
            legal_lines = [l for l in lines if "Section" in l or "Title" in l or "Summary" in l or "Text" in l]
            synthesized = "\n".join(legal_lines[:15])
            return (
                f"Based on the provisions of Nepal's Lands Act, 2021 (1964):\n\n"
                f"{synthesized}\n\n"
                f"Note: The above explanation is compiled directly from official legal section records."
            )

        return (
            "Nepal's Lands Act, 2021 (1964) regulates land ownership ceiling limits, tenancy rights, "
            "rent (Kut), land classification, and dispute procedures. Please specify a section number or scenario."
        )


def get_llm_service() -> LLMService:
    """Factory dependency for LLMService."""
    return LLMService()
