"""
Qdrant Cloud Vector Database Connection Manager.
"""

from typing import Any, Dict, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance
from app.core.config import settings
from app.core.constants import VECTOR_SIZE
from app.core.logging import logger

_qdrant_client_instance: Optional[QdrantClient] = None


def _is_placeholder(value: Optional[str]) -> bool:
    if not value:
        return True
    lower = value.strip().lower()
    return (
        not lower
        or "your-qdrant" in lower
        or "your_" in lower
        or lower in {"changeme", "placeholder", "none", "null"}
    )


def is_qdrant_configured() -> bool:
    """Returns True if QDRANT_URL and QDRANT_API_KEY appear to be configured."""
    return not _is_placeholder(settings.QDRANT_URL) and not _is_placeholder(settings.QDRANT_API_KEY)


def reset_qdrant_client() -> None:
    """Resets the cached QdrantClient singleton (useful for testing or reconnection)."""
    global _qdrant_client_instance
    _qdrant_client_instance = None


def get_qdrant_client() -> QdrantClient:
    """
    Returns or creates a singleton instance of QdrantClient connected to Qdrant Cloud.
    Raises RuntimeError with a descriptive message if configuration is missing or connection fails.
    """
    global _qdrant_client_instance

    if _qdrant_client_instance is not None:
        return _qdrant_client_instance

    if _is_placeholder(settings.QDRANT_URL):
        raise RuntimeError(
            "QDRANT_URL is not configured. Set a valid Qdrant Cloud URL in environment variables."
        )

    if _is_placeholder(settings.QDRANT_API_KEY):
        raise RuntimeError(
            "QDRANT_API_KEY is not configured. Set a valid Qdrant Cloud API key in environment variables."
        )

    try:
        client = QdrantClient(
            url=settings.QDRANT_URL.strip(),
            api_key=settings.QDRANT_API_KEY.strip(),
            timeout=15.0,
        )
        # Verify connectivity eagerly so misconfiguration surfaces clearly
        client.get_collections()
        _qdrant_client_instance = client
        logger.info(
            f"Connected to Qdrant Cloud collection='{settings.QDRANT_COLLECTION}'."
        )
        return _qdrant_client_instance
    except Exception as e:
        logger.error(f"Failed to connect to Qdrant Cloud: {e}")
        raise RuntimeError(f"Qdrant Cloud connection failed: {e}") from e


def check_qdrant_health() -> Dict[str, Any]:
    """
    Inspects Qdrant Cloud connectivity and verifies collection existence and vector compatibility.
    Does not create, delete, or modify collections.
    """
    collection_name = settings.QDRANT_COLLECTION
    if not is_qdrant_configured():
        return {
            "status": "unconfigured",
            "collection": collection_name,
            "error": "QDRANT_URL or QDRANT_API_KEY is missing or set to a placeholder."
        }

    try:
        client = get_qdrant_client()
        collections = [c.name for c in client.get_collections().collections]
        if collection_name not in collections:
            return {
                "status": "missing_collection",
                "collection": collection_name,
                "error": f"Collection '{collection_name}' does not exist in Qdrant Cloud."
            }

        info = client.get_collection(collection_name=collection_name)
        vectors_cfg = getattr(getattr(info, "config", None), "params", None)
        vectors_params = getattr(vectors_cfg, "vectors", None)

        named_vectors = isinstance(vectors_params, dict)
        vec_size = getattr(vectors_params, "size", None)
        distance = str(getattr(vectors_params, "distance", "")) if vectors_params else None
        points_count = getattr(info, "points_count", None)
        dimension_match = False if named_vectors else (vec_size == VECTOR_SIZE) if vec_size is not None else None
        distance_match = False if named_vectors else (distance == str(Distance.COSINE)) if distance is not None else None
        compatibility = (
            dimension_match and distance_match
            if dimension_match is not None and distance_match is not None
            else None
        )

        if compatibility is True and points_count == 0:
            status = "empty_collection"
        elif compatibility is True:
            status = "connected"
        elif compatibility is False:
            status = "incompatible"
        else:
            status = "configuration_unknown"
        return {
            "status": status,
            "collection": collection_name,
            "points_count": points_count,
            "vector_size": vec_size,
            "expected_vector_size": VECTOR_SIZE,
            "distance": distance,
            "embedding_model": settings.EMBEDDING_MODEL_NAME,
            "compatible": compatibility,
        }
    except Exception as e:
        return {
            "status": "error",
            "collection": collection_name,
            "error": str(e),
        }


def ensure_collection_exists(client: Optional[QdrantClient] = None) -> None:
    """
    Verifies Qdrant Cloud connectivity and logs collection & vector compatibility status.
    Never overwrites or recreates an existing production collection.
    """
    collection_name = settings.QDRANT_COLLECTION

    if client is None:
        client = get_qdrant_client()

    collections = [c.name for c in client.get_collections().collections]

    if collection_name not in collections:
        logger.warning(
            f"Qdrant collection '{collection_name}' was not found in Qdrant Cloud. "
            "Upload your pre-computed embeddings using knowledge_base/scripts/upload_qdrant.py."
        )
        return

    info = client.get_collection(collection_name=collection_name)
    vectors_params = getattr(getattr(getattr(info, "config", None), "params", None), "vectors", None)
    vec_size = getattr(vectors_params, "size", None)
    distance = getattr(vectors_params, "distance", None)
    points_count = getattr(info, "points_count", 0)

    if vec_size is not None and vec_size != VECTOR_SIZE:
        raise RuntimeError(
            f"Qdrant collection '{collection_name}' vector size mismatch: "
            f"collection has {vec_size}, embedding model '{settings.EMBEDDING_MODEL_NAME}' produces {VECTOR_SIZE}."
        )
    elif distance is not None and distance != Distance.COSINE:
        raise RuntimeError(
            f"Qdrant collection '{collection_name}' uses distance={distance} (expected Cosine)."
        )
    elif isinstance(vectors_params, dict):
        raise RuntimeError(
            f"Qdrant collection '{collection_name}' uses named vectors; "
            "MIRA requires one unnamed dense vector."
        )
    else:
        logger.info(
            f"Qdrant collection '{collection_name}' verified (points={points_count}, size={vec_size}, distance={distance})."
        )
