"""
TASK 1: extract_pdf.py

Extracts text page-by-page from Nepal's LandAct.pdf using PyMuPDF.
Preserves page numbers, cleans header/footer noise, and saves structured extracted text to processed directory.
"""

import os
import json
import fitz
from typing import List, Dict, Any

RAW_PDF_PATH = os.path.join("knowledge_base", "raw", "LandAct.pdf")
PROCESSED_DIR = os.path.join("knowledge_base", "processed")
OUTPUT_PAGES_JSON = os.path.join(PROCESSED_DIR, "raw_pages.json")


def clean_page_text(text: str) -> str:
    """
    Cleans repetitive website headers and footers from page text while preserving legal content.

    Args:
        text: Raw page text string.

    Returns:
        str: Cleaned text string.
    """
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        # Filter out web headers
        if stripped == "www.lawcommission.gov.np":
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def extract_pdf_pages(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Opens PDF using PyMuPDF fitz, extracts each page text along with page number.

    Args:
        pdf_path: Absolute or relative path to LandAct.pdf.

    Returns:
        List[Dict[str, Any]]: Array of page objects containing page_number, raw_text, clean_text.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at path: {pdf_path}")

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    print(f"[extract_pdf] Processing '{pdf_path}' ({total_pages} total pages)...")

    extracted_pages = []
    for page_idx in range(total_pages):
        page = doc[page_idx]
        page_num = page_idx + 1
        raw_text = page.get_text("text")
        clean_txt = clean_page_text(raw_text)

        extracted_pages.append({
            "page_number": page_num,
            "raw_text": raw_text,
            "clean_text": clean_txt
        })

    doc.close()
    print(f"[extract_pdf] Successfully extracted {len(extracted_pages)} pages.")
    return extracted_pages


def main():
    """Main execution entry point for extract_pdf.py."""
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    pages = extract_pdf_pages(RAW_PDF_PATH)

    with open(OUTPUT_PAGES_JSON, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2, ensure_ascii=False)

    print(f"[extract_pdf] Extracted page data saved to: {OUTPUT_PAGES_JSON}")


if __name__ == "__main__":
    main()
