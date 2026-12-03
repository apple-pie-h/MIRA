"""Safely create the configured Qdrant collection if missing and upload legal sections.

Usage:
    python knowledge_base/scripts/upload_qdrant.py
    python knowledge_base/scripts/upload_qdrant.py --upsert-existing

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
from app.core.constants import EMBEDDING_MODEL, VECTOR_SIZE

load_dotenv()

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_LAND_ACT_JSON = os.path.join(PROCESSED_DIR, "land_act.json")
INPUT_EMBEDDINGS_PKL = os.path.join(PROCESSED_DIR, "embeddings.pkl")

COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "land_act").strip()


def connect_qdrant() -> QdrantClient:
    """
    Establishes connection to Qdrant Cloud using QDRANT_URL and QDRANT_API_KEY.
    """
    qdrant_url = (os.getenv("QDRANT_URL") or "").strip()
    qdrant_api_key = (os.getenv("QDRANT_API_KEY") or "").strip()

    if not qdrant_url or "your-qdrant" in qdrant_url.lower() or "placeholder" in qdrant_url.lower():
        raise RuntimeError("QDRANT_URL is not set to a valid Qdrant Cloud cluster URL.")
    if not qdrant_api_key or "your-qdrant" in qdrant_api_key.lower() or "placeholder" in qdrant_api_key.lower():
        raise RuntimeError("QDRANT_API_KEY is not set to a valid Qdrant Cloud API key.")
    if not COLLECTION_NAME:
        raise RuntimeError("QDRANT_COLLECTION must not be empty.")

    client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key, timeout=30.0)
    client.get_collections()
    print(f"[upload_qdrant] Connected to Qdrant Cloud ({qdrant_url}).")
    return client


def upload_sections_to_qdrant(
    client: QdrantClient,
    sections: List[Dict[str, Any]],
    embeddings_map: Dict[str, Dict[str, List[float]]],
    upsert_existing: bool = False,
) -> None:
    """
    Creates a missing compatible collection and uploads points. Existing populated
    collections require explicit opt-in before deterministic point IDs are upserted.
    """
    points = []
    missing_vectors = []
    for idx, s in enumerate(sections):
        sec_id = s.get("id", f"section_{s.get('section_number')}")
        emb_data = embeddings_map.get(sec_id, {})

        # Primary vector for text search (text_embedding or summary_embedding)
        vector = emb_data.get("text_embedding")
        if vector is None:
            vector = emb_data.get("summary_embedding")

        if vector is None:
            missing_vectors.append(sec_id)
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

    if missing_vectors:
        raise ValueError(
            "Missing precomputed vectors for sections: " + ", ".join(missing_vectors)
        )
    if not points:
        raise ValueError("No sections with vectors were available to upload.")

    collections = [c.name for c in client.get_collections().collections]
    collection_exists = COLLECTION_NAME in collections
    if collection_exists:
        info = client.get_collection(COLLECTION_NAME)
        vectors_config = getattr(
            getattr(getattr(info, "config", None), "params", None),
            "vectors",
            None,
        )
        if isinstance(vectors_config, dict):
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' uses named vectors; "
                "MIRA requires one unnamed 384-dimensional Cosine vector."
            )
        existing_size = getattr(vectors_config, "size", None)
        existing_distance = getattr(vectors_config, "distance", None)
        if existing_size != VECTOR_SIZE:
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' has vector size {existing_size}; "
                f"the '{EMBEDDING_MODEL}' model requires {VECTOR_SIZE}."
            )
        if existing_distance != Distance.COSINE:
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' uses distance {existing_distance}; "
                "MIRA requires Cosine distance."
            )

        points_count = getattr(info, "points_count", None)
        if points_count != 0 and not upsert_existing:
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' contains existing points or its point count "
                "is unavailable. Review the collection, then rerun with --upsert-existing "
                "only if replacing/upserting the dataset's deterministic point IDs is intended."
            )
        print(f"[upload_qdrant] Using existing compatible collection '{COLLECTION_NAME}'.")
    else:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )
        print(
            f"[upload_qdrant] Created collection '{COLLECTION_NAME}' "
            f"(model={EMBEDDING_MODEL}, size={VECTOR_SIZE}, distance=Cosine)."
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
    )
    print(f"[upload_qdrant] Successfully uploaded {len(points)} points to collection '{COLLECTION_NAME}'.")


def main():
    parser = argparse.ArgumentParser(description="Upload Lands Act embeddings to Qdrant Cloud.")
    parser.add_argument(
        "--upsert-existing",
        action="store_true",
        help="Allow upserting deterministic point IDs into a populated compatible collection.",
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
    upload_sections_to_qdrant(
        client,
        sections,
        embeddings_map,
        upsert_existing=args.upsert_existing,
    )


if __name__ == "__main__":
    main()
