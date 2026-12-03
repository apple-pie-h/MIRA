"""
Embedding generation service using sentence-transformers (BAAI/bge-small-en-v1.5).
"""

from threading import Lock
from typing import List, Union
from app.core.config import settings
from app.core.constants import VECTOR_SIZE
from app.core.logging import logger

_model_instance = None
_model_lock = Lock()


class EmbeddingService:
    """
    Service for generating dense vector embeddings for texts, titles, and summaries.
    """

    def __init__(self, model_name: str = settings.EMBEDDING_MODEL_NAME):
        global _model_instance
        with _model_lock:
            if _model_instance is None:
                logger.info(f"Loading SentenceTransformer model: {model_name}")
                from sentence_transformers import SentenceTransformer

                _model_instance = SentenceTransformer(model_name, device="cpu")
            self.model = _model_instance
        dimension = self.model.get_sentence_embedding_dimension()
        if dimension != VECTOR_SIZE:
            raise RuntimeError(
                f"Embedding model '{model_name}' produces {dimension} dimensions; "
                f"the Qdrant collection requires {VECTOR_SIZE}."
            )

    def encode(self, texts: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
        """
        Encodes single text or list of texts into embedding vectors.

        Args:
            texts: Input string or list of strings.

        Returns:
            Union[List[float], List[List[float]]]: Vector list or matrix of vectors.
        """
        if isinstance(texts, str):
            embeddings = self.model.encode([texts], normalize_embeddings=True)
            return embeddings[0].tolist()

        embeddings = self.model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()


def get_embedding_service() -> EmbeddingService:
    """Factory dependency for EmbeddingService."""
    return EmbeddingService()
