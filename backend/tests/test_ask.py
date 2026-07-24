import sys
import os
import json
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

# Add backend folder to python path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app

def test_ask_empty_query():
    client = TestClient(app)
    
    # Empty query should return 400
    response = client.post(
        "/api/v1/ask",
        json={"query": "   ", "history": []}
    )
    assert response.status_code == 400
    assert "whitespace" in response.json()["detail"].lower()


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_ask_valid_query_without_debug(mock_generate):
    mock_generate.return_value = "Mocked legal answer explaining rights, responsibilities, etc."
    client = TestClient(app)
    os.environ["DEBUG"] = "false"
    
    # Valid query
    response = client.post(
        "/api/v1/ask",
        json={"query": "What are landowner ceiling limits?", "history": []}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert "answer" in data
    assert "citations" in data
    assert "context_used" in data
    assert "debug_info" not in data or data["debug_info"] is None
    
    # Verify citations structure
    assert len(data["citations"]) > 0
    cit = data["citations"][0]
    assert "section_number" in cit
    assert "title" in cit
    assert "page_number" in cit
    assert "score" in cit
    assert "legal_category" in cit
    assert "original_text" in cit


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_ask_valid_query_with_debug(mock_generate):
    mock_generate.return_value = "Mocked legal answer explaining rights, responsibilities, etc."
    client = TestClient(app)
    os.environ["DEBUG"] = "true"
    
    # Valid query with debug = true
    response = client.post(
        "/api/v1/ask",
        json={"query": "What are landowner ceiling limits?", "history": []}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "debug_info" in data
    debug = data["debug_info"]
    assert "retrieval_time" in debug
    assert "generation_time" in debug
    assert "retrieved_section_ids" in debug
    assert "prompt_length" in debug
    assert "number_of_citations" in debug
    assert debug["number_of_citations"] == len(data["citations"])


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_ask_groq_failure(mock_generate):
    # Mock Groq to throw an exception
    mock_generate.side_effect = RuntimeError("API key is invalid")
    client = TestClient(app)
    
    response = client.post(
        "/api/v1/ask",
        json={"query": "What are landowner ceiling limits?", "history": []}
    )
    
    # Assertions for 500 error when Groq fails
    assert response.status_code == 500
    assert "llm generation failed" in response.json()["detail"].lower()
