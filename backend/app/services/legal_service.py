"""
Legal Knowledge Base service for direct section lookups and filtering.
"""

import os
import json
from typing import List, Optional, Dict, Any
from app.core.config import settings
from app.core.logging import logger
from app.schemas.legal import LegalSectionSchema


class LegalService:
    """
    Service for querying structured legal sections from land_act.json.
    """

    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            data_path = os.path.join(settings.PROCESSED_DATA_DIR, "land_act.json")

        self.data_path = data_path
        self._sections_cache: Optional[List[Dict[str, Any]]] = None

    def _load_data(self) -> List[Dict[str, Any]]:
        if self._sections_cache is not None:
            return self._sections_cache

        if os.path.exists(self.data_path):
            with open(self.data_path, "r", encoding="utf-8") as f:
                self._sections_cache = json.load(f)
                logger.info(f"Loaded {len(self._sections_cache)} sections from {self.data_path}")
        else:
            logger.warning(f"Data file not found at {self.data_path}. Returning empty list.")
            self._sections_cache = []

        return self._sections_cache

    def get_all_sections(self) -> List[LegalSectionSchema]:
        """Returns all legal sections in the knowledge base."""
        raw = self._load_data()
        return [LegalSectionSchema(**item) for item in raw]

    def get_section_by_number(self, section_number: str) -> Optional[LegalSectionSchema]:
        """
        Retrieves a section by its section number (e.g., '1', '3A', '25').

        Args:
            section_number: Section number string.

        Returns:
            Optional[LegalSectionSchema]: Section model or None.
        """
        raw = self._load_data()
        target = section_number.strip().upper()
        for item in raw:
            if str(item.get("section_number")).strip().upper() == target:
                return LegalSectionSchema(**item)
        return None

    def filter_by_category(self, category: str) -> List[LegalSectionSchema]:
        """
        Filters sections by legal category.

        Args:
            category: Legal category name.

        Returns:
            List[LegalSectionSchema]: Matching sections.
        """
        raw = self._load_data()
        target = category.lower()
        results = [
            LegalSectionSchema(**item)
            for item in raw
            if target in item.get("legal_category", "").lower()
        ]
        return results

    def search_sections_text(self, query: str, top_k: int = 10) -> List[LegalSectionSchema]:
        """
        Keyword search over titles, summaries, and legal text.

        Args:
            query: User search query.
            top_k: Max results.

        Returns:
            List[LegalSectionSchema]: Ranked section results.
        """
        raw = self._load_data()
        q_terms = [t.lower() for t in query.split()]

        scored = []
        for item in raw:
            text_to_search = f"{item.get('title', '')} {item.get('plain_summary', '')} {item.get('original_text', '')} {' '.join(item.get('keywords', []))}".lower()
            score = sum(1 for term in q_terms if term in text_to_search)
            if score > 0:
                scored.append((score, item))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [LegalSectionSchema(**item) for _, item in scored[:top_k]]


def get_legal_service() -> LegalService:
    """Factory dependency for LegalService."""
    return LegalService()
