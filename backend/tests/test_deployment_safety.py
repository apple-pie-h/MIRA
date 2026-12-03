import asyncio
import os
import sys
import time
import types
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest
from qdrant_client.models import Distance

sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.core.config import Settings, settings
from app.core.constants import VECTOR_SIZE
from app.database.qdrant import check_qdrant_health
from app.services import embedding_service
from app.services.llm_service import GroqProvider, LLMService
from knowledge_base.scripts import upload_qdrant


def test_production_configuration_reports_missing_required_values():
    config = Settings(
        ENVIRONMENT="production",
        CORS_ORIGINS="https://mira-example.vercel.app",
        GROQ_API_KEY=None,
        GROQ_MODEL=None,
        QDRANT_URL=None,
        QDRANT_API_KEY=None,
    )

    errors = config.production_configuration_errors()

    assert any("GROQ_API_KEY" in error for error in errors)
    assert any("GROQ_MODEL" in error for error in errors)
    assert any("QDRANT_URL" in error for error in errors)
    assert any("QDRANT_API_KEY" in error for error in errors)


def test_production_configuration_rejects_local_qdrant_url():
    config = Settings(
        ENVIRONMENT="production",
        CORS_ORIGINS="https://mira-example.vercel.app",
        GROQ_API_KEY="test-key",
        GROQ_MODEL="openai/gpt-oss-120b",
        QDRANT_URL="http://localhost:6333",
        QDRANT_API_KEY="test-key",
    )

    assert any("QDRANT_URL must use HTTPS" in error for error in config.production_configuration_errors())


def test_llm_provider_name_is_normalized():
    with (
        patch.object(settings, "LLM_PROVIDER", "Groq"),
        patch.object(settings, "GROQ_API_KEY", "test-key"),
        patch.object(settings, "GROQ_MODEL", "openai/gpt-oss-120b"),
    ):
        service = LLMService()

    assert service.provider_name == "groq"
    assert service.provider is not None
    assert service.configuration_error is None


def test_groq_request_uses_current_completion_token_field():
    response = SimpleNamespace(
        status_code=200,
        json=lambda: {"choices": [{"message": {"content": "OK"}}]},
    )
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.post.return_value = response
    provider = GroqProvider("test-key", "openai/gpt-oss-120b")

    with patch("app.services.llm_service.httpx.AsyncClient", return_value=client):
        result = asyncio.run(
            provider.generate(
                system_prompt="System",
                user_prompt="Reply OK.",
                max_tokens=123,
            )
        )

    payload = client.post.await_args.kwargs["json"]
    assert result == "OK"
    assert payload["max_completion_tokens"] == 123
    assert "max_tokens" not in payload


def test_uploader_refuses_populated_collection_without_opt_in():
    client = Mock()
    client.get_collections.return_value = SimpleNamespace(
        collections=[SimpleNamespace(name="land_act")]
    )
    client.get_collection.return_value = SimpleNamespace(
        config=SimpleNamespace(
            params=SimpleNamespace(
                vectors=SimpleNamespace(size=VECTOR_SIZE, distance=Distance.COSINE)
            )
        ),
        points_count=5,
    )
    sections = [{"id": "section_1", "section_number": 1}]
    embeddings = {"section_1": {"text_embedding": [0.0] * VECTOR_SIZE}}

    with patch.object(upload_qdrant, "COLLECTION_NAME", "land_act"):
        with pytest.raises(RuntimeError, match="--upsert-existing"):
            upload_qdrant.upload_sections_to_qdrant(client, sections, embeddings)

    client.upsert.assert_not_called()
    client.create_collection.assert_not_called()


def test_qdrant_health_marks_empty_collection_degraded():
    client = Mock()
    client.get_collections.return_value = SimpleNamespace(
        collections=[SimpleNamespace(name="land_act")]
    )
    client.get_collection.return_value = SimpleNamespace(
        config=SimpleNamespace(
            params=SimpleNamespace(
                vectors=SimpleNamespace(size=VECTOR_SIZE, distance=Distance.COSINE)
            )
        ),
        points_count=0,
    )

    with (
        patch("app.database.qdrant.is_qdrant_configured", return_value=True),
        patch("app.database.qdrant.get_qdrant_client", return_value=client),
        patch("app.database.qdrant.settings.QDRANT_COLLECTION", "land_act"),
    ):
        health = check_qdrant_health()

    assert health["status"] == "empty_collection"
    assert health["compatible"] is True


def test_embedding_model_initialization_is_thread_safe_and_cpu_only():
    calls = []

    class FakeSentenceTransformer:
        def __init__(self, model_name, device):
            calls.append((model_name, device))
            time.sleep(0.02)

        def get_sentence_embedding_dimension(self):
            return VECTOR_SIZE

    fake_module = types.ModuleType("sentence_transformers")
    fake_module.SentenceTransformer = FakeSentenceTransformer

    with patch.object(embedding_service, "_model_instance", None):
        with patch.dict(sys.modules, {"sentence_transformers": fake_module}):
            with ThreadPoolExecutor(max_workers=8) as executor:
                services = list(
                    executor.map(lambda _: embedding_service.EmbeddingService(), range(16))
                )

    assert calls == [(settings.EMBEDDING_MODEL_NAME, "cpu")]
    assert all(service.model is services[0].model for service in services)
