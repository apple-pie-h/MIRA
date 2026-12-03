import sys
import os
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

# Add backend folder to python path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app
from app.services.llm_service import verify_groq_connection


def test_startup_verify_groq_success():
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.status_code = 200

        with patch("app.core.config.settings.GROQ_API_KEY", "dummy_key"):
            with patch("app.core.config.settings.GROQ_MODEL", "openai/gpt-oss-120b"):
                import asyncio
                result = asyncio.run(verify_groq_connection())
                assert result is True


def test_startup_verify_groq_failure():
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.status_code = 403

        with patch("app.core.config.settings.GROQ_API_KEY", "dummy_key"):
            with patch("app.core.config.settings.GROQ_MODEL", "openai/gpt-oss-120b"):
                import asyncio
                result = asyncio.run(verify_groq_connection())
                assert result is False


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_chat_success_logging_and_debug(mock_generate):
    mock_generate.return_value = "Verified chat answers from Groq."
    client = TestClient(app)

    response = client.post(
        "/api/v1/chat/",
        json={"query": "Who is landowner?", "top_k": 5}
    )

    assert response.status_code == 200
    data = response.json()
    assert "debug_info" in data
    debug = data["debug_info"]
    assert debug["groq_used"] is True
    assert debug["fallback_used"] is False
    assert len(data["citations"]) > 0


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_chat_failure_returns_readable_error(mock_generate):
    mock_generate.side_effect = RuntimeError("Mocked Groq server error")
    client = TestClient(app)

    response = client.post(
        "/api/v1/chat/",
        json={"query": "Who is landowner?", "top_k": 5}
    )

    assert response.status_code == 500
    data = response.json()
    assert "llm generation failed" in data["detail"].lower()
