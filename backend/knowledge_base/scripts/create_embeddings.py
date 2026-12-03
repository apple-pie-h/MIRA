"""
TASK 4: create_embeddings.py

Generates dense vector embeddings using model 'BAAI/bge-small-en-v1.5'.
Generates separate embeddings for:
- title
- plain_summary
- original_text

Stores the dictionary mapping in knowledge_base/processed/embeddings.pkl.
"""

import os
import json
import pickle
from typing import Dict, Any, List
from sentence_transformers import SentenceTransformer
from app.core.constants import EMBEDDING_MODEL, VECTOR_SIZE

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_LAND_ACT_JSON = os.path.join(PROCESSED_DIR, "land_act.json")
OUTPUT_EMBEDDINGS_PKL = os.path.join(PROCESSED_DIR, "embeddings.pkl")

MODEL_NAME = EMBEDDING_MODEL


def create_section_embeddings(sections: List[Dict[str, Any]]) -> Dict[str, Dict[str, List[float]]]:
    """
    Encodes title, plain_summary, and original_text separately for each legal section.

    Args:
        sections: List of section dictionary objects.

    Returns:
        Dict[str, Dict[str, List[float]]]: Dictionary mapping section_id to separate field embeddings.
    """
    print(f"[create_embeddings] Loading embedding model '{MODEL_NAME}'...")
    model = SentenceTransformer(MODEL_NAME)
    dimension = model.get_sentence_embedding_dimension()
    if dimension != VECTOR_SIZE:
        raise RuntimeError(
            f"Embedding model '{MODEL_NAME}' produces {dimension} dimensions; "
            f"the Qdrant collection requires {VECTOR_SIZE}."
        )

    embeddings_map = {}
    total = len(sections)

    print(f"[create_embeddings] Encoding {total} sections separately for title, summary, and text...")

    titles = [s.get("title", "") for s in sections]
    summaries = [s.get("plain_summary", "") for s in sections]
    texts = [s.get("original_text", "") for s in sections]

    # Perform batch encoding for efficiency
    title_vectors = model.encode(titles, normalize_embeddings=True)
    summary_vectors = model.encode(summaries, normalize_embeddings=True)
    text_vectors = model.encode(texts, normalize_embeddings=True)

    for i, s in enumerate(sections):
        sec_id = s.get("id", f"section_{s.get('section_number')}")
        embeddings_map[sec_id] = {
            "title_embedding": title_vectors[i].tolist(),
            "summary_embedding": summary_vectors[i].tolist(),
            "text_embedding": text_vectors[i].tolist()
        }

    print(f"[create_embeddings] Completed embedding generation for {len(embeddings_map)} sections.")
    return embeddings_map


def main():
    """Main execution entry point for create_embeddings.py."""
    if not os.path.exists(INPUT_LAND_ACT_JSON):
        raise FileNotFoundError(f"Input file '{INPUT_LAND_ACT_JSON}' not found. Run build_json.py first.")

    with open(INPUT_LAND_ACT_JSON, "r", encoding="utf-8") as f:
        sections = json.load(f)

    embeddings_map = create_section_embeddings(sections)

    os.makedirs(PROCESSED_DIR, exist_ok=True)
    with open(OUTPUT_EMBEDDINGS_PKL, "wb") as f:
        pickle.dump(embeddings_map, f)

    print(f"[create_embeddings] Embeddings pickle file created successfully: {OUTPUT_EMBEDDINGS_PKL}")


if __name__ == "__main__":
    main()
