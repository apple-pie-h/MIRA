"""
TASK 2: detect_sections.py

Detects legal sections using official headings instead of arbitrary word chunks.
Preserves section numbers, section titles, exact original legal text, and page numbers.
"""

import os
import re
import json
from typing import List, Dict, Any

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_PAGES_JSON = os.path.join(PROCESSED_DIR, "raw_pages.json")
OUTPUT_SECTIONS_JSON = os.path.join(PROCESSED_DIR, "detected_sections.json")


def clean_legal_text(text: str) -> str:
    """
    Cleans raw section text, removing headers and superfluous whitespace.
    """
    text = re.sub(r'www\.lawcommission\.gov\.np', '', text)
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        stripped = line.strip()
        # Omit standalone header page numbers or website footers
        if re.match(r'^\d+$', stripped) and len(stripped) <= 3:
            continue
        cleaned.append(line)
    res = "\n".join(cleaned)
    res = re.sub(r'\n{3,}', '\n\n', res)
    return res.strip()


def detect_sections_from_pages(pages_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Scans full page text using regex heading rules to detect legal sections.

    Args:
        pages_data: List of page objects with page_number and clean_text.

    Returns:
        List[Dict[str, Any]]: Array of detected legal section dicts.
    """
    full_text = ""
    page_char_map = []
    current_char = 0

    for page in pages_data:
        p_text = page["clean_text"]
        p_num = page["page_number"]
        page_char_map.append({
            "page_number": p_num,
            "start": current_char,
            "end": current_char + len(p_text)
        })
        full_text += p_text
        current_char += len(p_text)

    # Regex matches section numbers like '1.', '3A.', '51E.', with title terminating in ':' or '.'
    section_heading_regex = re.compile(
        r'(?:^|\n)\s*(\d+[A-Za-z]*)(?:\.\d+)?\.\s*\n?\s*([A-Z][^\n:]+?:)',
        re.MULTILINE
    )

    matches = list(section_heading_regex.finditer(full_text))
    print(f"[detect_sections] Identified {len(matches)} section headings in document text.")

    sections = []
    for i in range(len(matches)):
        m = matches[i]
        sec_num = m.group(1).upper()
        raw_title = m.group(2).replace('\n', ' ').strip()
        if raw_title.endswith(':'):
            raw_title = raw_title[:-1].strip()

        start_pos = m.start()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)

        raw_sec_text = full_text[start_pos:end_pos].strip()
        clean_sec_text = clean_legal_text(raw_sec_text)

        # Lookup page number based on character position
        page_num = 1
        for p_info in page_char_map:
            if p_info["start"] <= start_pos < p_info["end"]:
                page_num = p_info["page_number"]
                break

        sections.append({
            "section_number": sec_num,
            "title": raw_title,
            "page_number": page_num,
            "original_text": clean_sec_text
        })

    return sections


def main():
    """Main execution entry point for detect_sections.py."""
    if not os.path.exists(INPUT_PAGES_JSON):
        # Run extract_pdf if raw_pages.json doesn't exist
        from extract_pdf import extract_pdf_pages, RAW_PDF_PATH
        pages_data = extract_pdf_pages(RAW_PDF_PATH)
    else:
        with open(INPUT_PAGES_JSON, "r", encoding="utf-8") as f:
            pages_data = json.load(f)

    sections = detect_sections_from_pages(pages_data)

    os.makedirs(PROCESSED_DIR, exist_ok=True)
    with open(OUTPUT_SECTIONS_JSON, "w", encoding="utf-8") as f:
        json.dump(sections, f, indent=2, ensure_ascii=False)

    print(f"[detect_sections] Saved {len(sections)} sections to: {OUTPUT_SECTIONS_JSON}")


if __name__ == "__main__":
    main()
