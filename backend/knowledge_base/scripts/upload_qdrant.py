"""
TASK 5: upload_qdrant.py

Creates or updates a Qdrant Cloud collection (default: 'land_act') and uploads
points containing 384-dim BAAI/bge-small-en-v1.5 vector embeddings and full section metadata.

Usage:
    python knowledge_base/scripts/upload_qdrant.py
    python knowledge_base/scripts/upload_qdrant.py --recreate

Environment variables (loaded from backend/.env if present):
    QDRANT_URL
    QDRANT_API_KEY
    QDRANT_COLLECTION (default: land_act)
"""

import argparse
import os
import json
import pickle
from typing import Dict, Any, List
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

load_dotenv()

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_LAND_ACT_JSON = os.path.join(PROCESSED_DIR, "land_act.json")
INPUT_EMBEDDINGS_PKL = os.path.join(PROCESSED_DIR, "embeddings.pkl")

COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "land_act")
VECTOR_SIZE = 384


def connect_qdrant() -> QdrantClient:
    """
    Establishes connection to Qdrant Cloud using QDRANT_URL and QDRANT_API_KEY.
    """
    qdrant_url = (os.getenv("QDRANT_URL") or "").strip()
    qdrant_api_key = (os.getenv("QDRANT_API_KEY") or "").strip()

    if not qdrant_url or "your-qdrant" in qdrant_url.lower():
        raise RuntimeError("QDRANT_URL is not set to a valid Qdrant Cloud cluster URL.")
    if not qdrant_api_key or "your-qdrant" in qdrant_api_key.lower():
        raise RuntimeError("QDRANT_API_KEY is not set to a valid Qdrant Cloud API key.")

    client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key, timeout=30.0)
    client.get_collections()
    print(f"[upload_qdrant] Connected to Qdrant Cloud ({qdrant_url}).")
    return client


def upload_sections_to_qdrant(
    client: QdrantClient,
    sections: List[Dict[str, Any]],
    embeddings_map: Dict[str, Dict[str, List[float]]],
    recreate: bool = False,
) -> None:
    """
    Creates the Qdrant Cloud collection if missing (or recreates only if recreate=True)
    and upserts point vectors and payload metadata.
    """
    collections = [c.name for c in client.get_collections().collections]

    if COLLECTION_NAME in collections:
        if recreate:
            print(f"[upload_qdrant] --recreate passed. Recreating collection '{COLLECTION_NAME}'...")
            client.delete_collection(COLLECTION_NAME)
            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )
            print(f"[upload_qdrant] Created collection '{COLLECTION_NAME}' (size={VECTOR_SIZE}, Cosine distance).")
        else:
            info = client.get_collection(COLLECTION_NAME)
            existing_size = getattr(getattr(getattr(info, "config", None), "params", None), "vectors", None)
            vec_size = getattr(existing_size, "size", None)
            if vec_size is not None and vec_size != VECTOR_SIZE:
                raise RuntimeError(
                    f"Existing collection '{COLLECTION_NAME}' has vector size {vec_size}, "
                    f"expected {VECTOR_SIZE}. Pass --recreate to rebuild it."
                )
            print(f"[upload_qdrant] Using existing collection '{COLLECTION_NAME}' (upserting points)...")
    else:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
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

        if len(vector) != VECTOR_SIZE:
            raise ValueError(f"Vector dimension mismatch for {sec_id}: got {len(vector)}, expected {VECTOR_SIZE}")

        payload = {
            "id": sec_id,
            "section_number": str(s.get("section_number")),
            "title": str(s.get("title")),
            "page_number": int(s.get("page_number", 1)),
            "keywords": s.get("keywords", []),
            "legal_category": str(s.get("legal_category")),
            "plain_summary": str(s.get("plain_summary")),
            "original_text": str(s.get("original_text")),
            "citations": s.get("citations", []),
        }

        points.append(PointStruct(
            id=idx + 1,
            vector=vector,
            payload=payload,
        ))

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
    )
    print(f"[upload_qdrant] Successfully uploaded {len(points)} points to collection '{COLLECTION_NAME}'.")


def main():
    parser = argparse.ArgumentParser(description="Upload Lands Act embeddings to Qdrant Cloud.")
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Delete and recreate the collection before uploading (use with caution in production).",
    )
    args = parser.parse_args()

    if not os.path.exists(INPUT_LAND_ACT_JSON):
        raise FileNotFoundError(f"Input file '{INPUT_LAND_ACT_JSON}' missing.")

    if not os.path.exists(INPUT_EMBEDDINGS_PKL):
        raise FileNotFoundError(f"Embeddings file '{INPUT_EMBEDDINGS_PKL}' missing.")

    with open(INPUT_LAND_ACT_JSON, "r", encoding="utf-8") as f:
        sections = json.load(f)

    with open(INPUT_EMBEDDINGS_PKL, "rb") as f:
        embeddings_map = pickle.load(f)

    client = connect_qdrant()
    upload_sections_to_qdrant(client, sections, embeddings_map, recreate=args.recreate)


if __name__ == "__main__":
    main()
