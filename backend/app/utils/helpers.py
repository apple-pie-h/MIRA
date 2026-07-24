"""
General helper functions for BhumiSetu backend.
"""

import uuid
import re
from typing import List


def generate_uuid() -> str:
    """Generates a random UUID v4 string."""
    return str(uuid.uuid4())


def clean_text(text: str) -> str:
    """
    Cleans raw text by removing headers, extra whitespace, and junk artifacts.

    Args:
        text: Input string.

    Returns:
        str: Cleaned text string.
    """
    if not text:
        return ""

    # Remove repeated domain watermarks
    text = re.sub(r'www\.lawcommission\.gov\.np', '', text)
    # Remove standalone page numbers or footnote indicators
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    # Replace multiple whitespace/newlines with single spaces or double newlines
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def extract_keywords(text: str, top_n: int = 8) -> List[str]:
    """
    Extracts relevant domain keywords from text using frequency filtering.

    Args:
        text: Legal text content.
        top_n: Max keywords to return.

    Returns:
        List[str]: List of extracted keywords.
    """
    stop_words = {
        "the", "and", "to", "of", "a", "in", "is", "that", "for", "or", "by",
        "on", "as", "be", "with", "shall", "any", "this", "act", "such", "an",
        "may", "not", "person", "under", "land", "lands", "section", "sub",
        "other", "been", "have", "case", "made", "pursuant", "if", "or", "which"
    }

    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    freq = {}
    for w in words:
        if w not in stop_words:
            freq[w] = freq.get(w, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w[0] for w in sorted_words[:top_n]]
