"""
TASK 5: upload_qdrant.py

Creates a Qdrant collection named 'land_act' and uploads points containing vector embeddings and full section metadata.

Metadata payload fields:
- id
- section_number
- title
- page_number
- keywords
- legal_category
- plain_summary
- original_text
- citations
"""

import os
import json
import pickle
from typing import Dict, Any, List
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_LAND_ACT_JSON = os.path.join(PROCESSED_DIR, "land_act.json")
INPUT_EMBEDDINGS_PKL = os.path.join(PROCESSED_DIR, "embeddings.pkl")

COLLECTION_NAME = "land_act"
VECTOR_SIZE = 384
QDRANT_PATH = "./qdrant_db"


def connect_qdrant() -> QdrantClient:
    """
    Establishes connection to Qdrant local disk directory or server.

    Returns:
        QdrantClient: Active client instance.
    """
    os.makedirs(QDRANT_PATH, exist_ok=True)
    try:
        client = QdrantClient(path=QDRANT_PATH)
        print(f"[upload_qdrant] Connected to local Qdrant database at: {QDRANT_PATH}")
        return client
    except Exception as e:
        print(f"[upload_qdrant] Local path connection issue ({e}). Initializing in-memory Qdrant client.")
        return QdrantClient(":memory:")


def upload_sections_to_qdrant(
    client: QdrantClient,
    sections: List[Dict[str, Any]],
    embeddings_map: Dict[str, Dict[str, List[float]]]
) -> None:
    """
    Creates/recreates collection 'land_act' and uploads point vectors and payload metadata.

    Args:
        client: Active QdrantClient.
        sections: List of section dicts from land_act.json.
        embeddings_map: Pickled embeddings map.
    """
    collections = [c.name for c in client.get_collections().collections]

    if COLLECTION_NAME in collections:
        print(f"[upload_qdrant] Collection '{COLLECTION_NAME}' already exists. Recreating collection...")
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
    )
    print(f"[upload_qdrant] Created collection '{COLLECTION_NAME}' (size={VECTOR_SIZE}, Cosine distance).")

    points = []
    for idx, s in enumerate(sections):
        sec_id = s.get("id", f"section_{s.get('section_number')}")
        emb_data = embeddings_map.get(sec_id, {})

        # Primary vector for text search (text_embedding or summary_embedding)
        vector = emb_data.get("text_embedding") or emb_data.get("summary_embedding")

        if not vector:
            print(f"[upload_qdrant] Warning: Missing vector for {sec_id}. Skipping.")
            continue

        payload = {
            "id": sec_id,
            "section_number": str(s.get("section_number")),
            "title": str(s.get("title")),
            "page_number": int(s.get("page_number", 1)),
            "keywords": s.get("keywords", []),
            "legal_category": str(s.get("legal_category")),
            "plain_summary": str(s.get("plain_summary")),
            "original_text": str(s.get("original_text")),
            "citations": s.get("citations", [])
        }

        points.append(PointStruct(
            id=idx + 1,  # Numeric point ID
            vector=vector,
            payload=payload
        ))

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )
    print(f"[upload_qdrant] Successfully uploaded {len(points)} points to collection '{COLLECTION_NAME}'.")


def main():
    """Main execution entry point for upload_qdrant.py."""
    if not os.path.exists(INPUT_LAND_ACT_JSON):
        raise FileNotFoundError(f"Input file '{INPUT_LAND_ACT_JSON}' missing.")

    if not os.path.exists(INPUT_EMBEDDINGS_PKL):
        raise FileNotFoundError(f"Embeddings file '{INPUT_EMBEDDINGS_PKL}' missing.")

    with open(INPUT_LAND_ACT_JSON, "r", encoding="utf-8") as f:
        sections = json.load(f)

    with open(INPUT_EMBEDDINGS_PKL, "rb") as f:
        embeddings_map = pickle.load(f)

    client = connect_qdrant()
    upload_sections_to_qdrant(client, sections, embeddings_map)


if __name__ == "__main__":
    main()
