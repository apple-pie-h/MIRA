import sys
import os
import json
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

# Add backend folder to python path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app
from app.services.llm_service import verify_groq_connection

def test_startup_verify_groq_success():
    # Test verify_groq_connection with mock successful response
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.status_code = 200
        
        # Temporarily mock settings to have key
        with patch("app.core.config.settings.GROQ_API_KEY", "dummy_key"):
            import asyncio
            result = asyncio.run(verify_groq_connection())
            assert result is True


def test_startup_verify_groq_failure():
    # Test verify_groq_connection with mock failed response
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.status_code = 403
        
        with patch("app.core.config.settings.GROQ_API_KEY", "dummy_key"):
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
    print("DEBUG_DICT:", debug)
    assert debug["groq_used"] is True
    assert debug["fallback_used"] is False


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_chat_failure_logging_and_fallback(mock_generate):
    # Mock Groq call to fail
    mock_generate.side_effect = RuntimeError("Mocked Groq server error")
    client = TestClient(app)
    
    response = client.post(
        "/api/v1/chat/",
        json={"query": "Who is landowner?", "top_k": 5}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "debug_info" in data
    debug = data["debug_info"]
    assert debug["groq_used"] is False
    assert debug["fallback_used"] is True
    assert "error" in debug
    assert "Mocked Groq server error" in debug["error"]
    assert "Based on the provisions of Nepal's Lands Act" in data["answer"]
