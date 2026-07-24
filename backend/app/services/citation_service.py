"""
Citation Extraction and Verification Service.
"""

import re
from typing import List, Dict, Any
from app.schemas.chat import CitationDetail
from app.services.legal_service import get_legal_service


class CitationService:
    """
    Service for identifying, verifying, and formatting legal citations from user queries or document text.
    """

    def __init__(self):
        self.legal_service = get_legal_service()

    def extract_section_references(self, text: str) -> List[str]:
        """
        Extracts references like 'Section 7', 'Sec. 25', 'Section 3A' from text.

        Args:
            text: Input text string.

        Returns:
            List[str]: Extracted section number strings.
        """
        pattern = r'\b(?:Section|Sec\.?|Clause)\s+(\d+[A-Za-z]?)\b'
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        # Deduplicate while preserving order
        seen = set()
        result = []
        for m in matches:
            upper_m = m.upper()
            if upper_m not in seen:
                seen.add(upper_m)
                result.append(upper_m)
        return result

    def get_citations_for_sections(self, section_numbers: List[str]) -> List[CitationDetail]:
        """
        Retrieves full CitationDetail objects for given section numbers.

        Args:
            section_numbers: List of section numbers.

        Returns:
            List[CitationDetail]: List of citation objects.
        """
        citations = []
        for num in section_numbers:
            sec = self.legal_service.get_section_by_number(num)
            if sec:
                citations.append(CitationDetail(
                    section_number=sec.section_number,
                    title=sec.title,
                    page_number=sec.page_number,
                    legal_category=sec.legal_category,
                    original_text=sec.original_text[:300] + "..." if len(sec.original_text) > 300 else sec.original_text
                ))
        return citations


def get_citation_service() -> CitationService:
    """Factory dependency for CitationService."""
    return CitationService()
