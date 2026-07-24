"""
Qdrant Vector Database Connection Manager.
"""

import os
from typing import Optional
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from app.core.config import settings
from app.core.constants import COLLECTION_NAME, VECTOR_SIZE
from app.core.logging import logger

_qdrant_client_instance: Optional[QdrantClient] = None


def get_qdrant_client() -> QdrantClient:
    """
    Returns or creates a singleton instance of QdrantClient.
    Falls back gracefully to local path or memory mode if server is unavailable.

    Returns:
        QdrantClient: Connected Qdrant client instance.
    """
    global _qdrant_client_instance

    if _qdrant_client_instance is not None:
        return _qdrant_client_instance

    # Try connecting to local disk path first if set, or local server
    if settings.QDRANT_PATH:
        os.makedirs(settings.QDRANT_PATH, exist_ok=True)
        try:
            _qdrant_client_instance = QdrantClient(path=settings.QDRANT_PATH)
            logger.info(f"Connected to Qdrant local storage at: {settings.QDRANT_PATH}")
            return _qdrant_client_instance
        except Exception as e:
            logger.warning(f"Could not connect to Qdrant path ({settings.QDRANT_PATH}): {e}")

    try:
        _qdrant_client_instance = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        logger.info(f"Connected to Qdrant server at {settings.QDRANT_HOST}:{settings.QDRANT_PORT}")
    except Exception as e:
        logger.warning(f"Qdrant server connection failed ({e}). Initializing in-memory Qdrant client.")
        _qdrant_client_instance = QdrantClient(":memory:")

    return _qdrant_client_instance


def ensure_collection_exists(client: Optional[QdrantClient] = None) -> None:
    """
    Ensures that the land_act collection exists with correct vector parameters.

    Args:
        client: Optional QdrantClient instance.
    """
    if client is None:
        client = get_qdrant_client()

    collections = [c.name for c in client.get_collections().collections]

    if COLLECTION_NAME not in collections:
        logger.info(f"Creating Qdrant collection '{COLLECTION_NAME}' with size={VECTOR_SIZE}...")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
        logger.info(f"Collection '{COLLECTION_NAME}' created successfully.")
    else:
        logger.info(f"Qdrant collection '{COLLECTION_NAME}' already exists.")
