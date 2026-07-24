"""
PDF and Legal Document Parsing utilities.
"""

import re
import fitz
from typing import List, Dict, Any
from app.core.logging import logger
from app.utils.helpers import clean_text


def parse_pdf_pages(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Extracts text page-by-page from a PDF file using PyMuPDF.

    Args:
        pdf_path: Path to the PDF file.

    Returns:
        List[Dict[str, Any]]: List of dicts containing page_number and raw/clean text.
    """
    doc = fitz.open(pdf_path)
    pages_data = []

    logger.info(f"Opening PDF for parsing: {pdf_path} ({len(doc)} pages)")

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        page_num = page_idx + 1
        raw_text = page.get_text("text")
        cleaned_text = clean_text(raw_text)

        pages_data.append({
            "page_number": page_num,
            "raw_text": raw_text,
            "clean_text": cleaned_text
        })

    doc.close()
    return pages_data


def detect_sections_from_pages(pages_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Detects legal sections from extracted page text using robust heading regex.

    Args:
        pages_data: List of page dictionaries.

    Returns:
        List[Dict[str, Any]]: List of detected section objects with boundaries.
    """
    full_doc_text = ""
    page_offsets = []

    # Combine text while tracking page character indices
    current_char_count = 0
    for page_info in pages_data:
        text = page_info["raw_text"]
        page_num = page_info["page_number"]
        page_offsets.append({
            "page_number": page_num,
            "start_char": current_char_count,
            "end_char": current_char_count + len(text)
        })
        full_doc_text += text
        current_char_count += len(text)

    # Regex pattern matching legal section numbers and titles in Nepal's Lands Act
    # Matches patterns like "1. Short title...", "3A. Provision...", "51E. Power...", etc.
    section_pattern = re.compile(
        r'(?:^|\n)\s*(\d+[A-Z]*)(?:\.\d+)?\.\s*\n?\s*([A-Z][^\n:]+?:)',
        re.MULTILINE
    )

    matches = list(section_pattern.finditer(full_doc_text))
    sections = []

    for i in range(len(matches)):
        m = matches[i]
        sec_num = m.group(1)
        title = m.group(2).strip().replace('\n', ' ')

        start_idx = m.start()
        end_idx = matches[i + 1].start() if i + 1 < len(matches) else len(full_doc_text)

        raw_sec_text = full_doc_text[start_idx:end_idx].strip()
        cleaned_sec_text = clean_text(raw_sec_text)

        # Determine page number based on start character offset
        page_number = 1
        for offset in page_offsets:
            if offset["start_char"] <= start_idx < offset["end_char"]:
                page_number = offset["page_number"]
                break

        sections.append({
            "section_number": sec_num,
            "title": title,
            "page_number": page_number,
            "original_text": cleaned_sec_text
        })

    logger.info(f"Detected {len(sections)} legal sections from PDF.")
    return sections
