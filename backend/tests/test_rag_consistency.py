import sys
import os
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_chat_and_ask_use_identical_rag_pipeline(mock_generate):
    captured_calls = []

    async def fake_generate(*args, **kwargs):
        captured_calls.append(kwargs)
        return "## Issue Identified\nLand Ceiling Limit\n\n## Simple Explanation\nSample grounded response."

    mock_generate.side_effect = fake_generate
    client = TestClient(app)
    os.environ["DEBUG"] = "false"

    payload = {
        "query": "What are landowner ceiling limits?",
        "history": [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello, how can I help with Nepal land laws?"},
        ],
        "language": "en",
    }

    chat_resp = client.post("/api/v1/chat/", json=payload)
    ask_resp = client.post("/api/v1/ask", json=payload)

    assert chat_resp.status_code == 200
    assert ask_resp.status_code == 200

    chat_data = chat_resp.json()
    ask_data = ask_resp.json()

    assert chat_data["answer"] == ask_data["answer"]
    assert [c["section_number"] for c in chat_data["citations"]] == [
        c["section_number"] for c in ask_data["citations"]
    ]
    assert len(captured_calls) == 2
    assert captured_calls[0]["system_prompt"] == captured_calls[1]["system_prompt"]
    assert captured_calls[0]["user_prompt"] == captured_calls[1]["user_prompt"]
    assert captured_calls[0]["history"] == captured_calls[1]["history"]
    assert captured_calls[0]["temperature"] == 0.2
    assert captured_calls[1]["temperature"] == 0.2


@patch("app.services.llm_service.LLMService.generate_response", new_callable=AsyncMock)
def test_nepali_language_does_not_pollute_query(mock_generate):
    mock_generate.return_value = "## पहिचान गरिएको विषय\nहदबन्दी सीमा"
    client = TestClient(app)

    response = client.post(
        "/api/v1/chat/",
        json={
            "query": "What is the ceiling limit for land ownership?",
            "history": [],
            "language": "ne",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "What is the ceiling limit for land ownership?"
    assert len(data["citations"]) > 0
    call_kwargs = mock_generate.call_args.kwargs
    assert "Devanagari script" in call_kwargs["user_prompt"]


def test_production_fails_loudly_when_qdrant_unconfigured():
    client = TestClient(app)
    with patch("app.core.config.settings.ENVIRONMENT", "production"):
        with patch("app.core.config.settings.QDRANT_URL", "https://your-qdrant-cluster-url"):
            response = client.post(
                "/api/v1/chat/",
                json={"query": "What is the ceiling limit?"},
            )
            assert response.status_code == 503
            assert "qdrant cloud" in response.json()["detail"].lower()


def test_health_endpoints_and_cors():
    client = TestClient(app)

    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json()["status"] == "online"

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    health_data = health_resp.json()
    assert "qdrant" in health_data
    assert "llm" in health_data

    # CORS preflight check for allowed localhost origin
    preflight = client.options(
        "/api/v1/chat/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "http://localhost:5173"
