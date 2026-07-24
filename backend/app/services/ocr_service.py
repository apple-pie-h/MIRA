"""
OCR and Document Processing Service using PyMuPDF.
"""

import os
from typing import Dict, Any, List
import fitz
from app.core.logging import logger
from app.utils.parser import detect_sections_from_pages
from app.utils.helpers import clean_text


class OCRService:
    """
    Service for parsing, OCR/text-extraction, and structural analysis of uploaded land documents.
    """

    async def process_document(self, file_path: str) -> Dict[str, Any]:
        """
        Extracts text from PDF/image documents and detects legal sections or keywords.

        Args:
            file_path: Path to local document file.

        Returns:
            Dict[str, Any]: Processing output with extracted_text, page_count, detected_sections.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        logger.info(f"Processing document via OCRService: {file_path}")

        pages_data = []
        doc = fitz.open(file_path)
        page_count = len(doc)

        for page_idx in range(page_count):
            page = doc[page_idx]
            raw_text = page.get_text("text")
            cleaned = clean_text(raw_text)
            pages_data.append({
                "page_number": page_idx + 1,
                "raw_text": raw_text,
                "clean_text": cleaned
            })

        full_extracted_text = "\n\n".join([p["clean_text"] for p in pages_data if p["clean_text"]])
        detected = detect_sections_from_pages(pages_data)
        detected_section_numbers = [s["section_number"] for s in detected]

        doc.close()

        summary = (
            f"Extracted {page_count} page(s). Identified {len(detected_section_numbers)} section reference(s)."
        )

        return {
            "filename": os.path.basename(file_path),
            "file_size_bytes": os.path.getsize(file_path),
            "page_count": page_count,
            "extracted_text": full_extracted_text[:4000],  # Return up to first 4000 chars
            "detected_sections": detected_section_numbers,
            "summary": summary
        }


def get_ocr_service() -> OCRService:
    """Factory dependency for OCRService."""
    return OCRService()
