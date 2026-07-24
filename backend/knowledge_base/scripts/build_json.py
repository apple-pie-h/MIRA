"""
TASK 3: build_json.py

Generates structured JSON objects for every legal section adhering to the required schema:
{
    "id": "",
    "act_name": "",
    "section_number": "",
    "title": "",
    "page_number": 1,
    "original_text": "",
    "plain_summary": "",
    "keywords": [],
    "legal_category": "",
    "citations": []
}

Summarizes each section faithfully without inventing rights or procedures.
Generates knowledge_base/processed/land_act.json and metadata.json.
"""

import os
import json
import re
from typing import List, Dict, Any

PROCESSED_DIR = os.path.join("knowledge_base", "processed")
INPUT_SECTIONS_JSON = os.path.join(PROCESSED_DIR, "detected_sections.json")
OUTPUT_LAND_ACT_JSON = os.path.join(PROCESSED_DIR, "land_act.json")
OUTPUT_METADATA_JSON = os.path.join(PROCESSED_DIR, "metadata.json")

ACT_NAME = "Lands Act, 2021 (1964)"


def classify_legal_category(section_number: str, title: str) -> str:
    """
    Categorizes section into standard domain categories based on section number and title.

    Args:
        section_number: Section number string.
        title: Section title.

    Returns:
        str: Legal category classification.
    """
    title_lower = title.lower()

    # Extract numerical part
    num_match = re.search(r'\d+', section_number)
    num = int(num_match.group(0)) if num_match else 0

    if num in [1, 2]:
        return "Preliminary & Definitions"
    elif num in range(3, 7) or "jimidari" in title_lower or "kipat" in title_lower:
        return "Abolition of Jimidari & Land Systems"
    elif num in range(7, 13) or "ceiling" in title_lower:
        return "Ceiling on Land Holding"
    elif num in range(13, 25) or "inventory" in title_lower or "acquisition" in title_lower:
        return "Land Inventory, Acquisition & Compensation"
    elif num in range(25, 33) or "tenancy" in title_lower or "tenant" in title_lower:
        return "Tenancy Rights & Protection"
    elif num in range(33, 40) or "rent" in title_lower or "kut" in title_lower:
        return "Fixation & Remission of Rent"
    elif num in range(40, 51) or "saving" in title_lower or "loan" in title_lower:
        return "Compulsory Savings & Debt Provisions"
    elif "51" in section_number or "land-use" in title_lower or "chaklabandi" in title_lower or "plotting" in title_lower:
        return "Land Use, Planning & Plotting"
    elif num in range(52, 61) or "committee" in title_lower or "punishment" in title_lower or "penalty" in title_lower:
        return "Offences, Penalties & Enforcement"
    else:
        return "Miscellaneous & Rule Making"


def generate_faithful_summary(section_number: str, title: str, original_text: str) -> str:
    """
    Generates a clear, faithful summary of the section without introducing ungrounded claims.

    Args:
        section_number: Section number string.
        title: Section title string.
        original_text: Cleaned original legal text.

    Returns:
        str: Faithful plain-English summary.
    """
    lines = [line.strip() for line in original_text.split('\n') if line.strip()]

    # Extract key sentences or core body
    body_text = " ".join(lines[1:]) if len(lines) > 1 else " ".join(lines)
    body_text = re.sub(r'\s+', ' ', body_text)

    # Truncate to first 300 characters cleanly for summary
    if len(body_text) > 350:
        summary_body = body_text[:340].rsplit(' ', 1)[0] + "..."
    else:
        summary_body = body_text

    return f"Section {section_number} ('{title}') establishes statutory provisions regarding {title.lower()}. Key details: {summary_body}"


def extract_keywords_from_section(title: str, text: str) -> List[str]:
    """
    Extracts relevant keywords from section title and body.
    """
    combined = f"{title} {text}".lower()
    stop_words = {
        "the", "and", "to", "of", "a", "in", "is", "that", "for", "or", "by",
        "on", "as", "be", "with", "shall", "any", "this", "act", "such", "an",
        "may", "not", "person", "under", "land", "lands", "section", "sub", "other"
    }
    words = re.findall(r'\b[a-zA-Z]{3,}\b', combined)
    freq = {}
    for w in words:
        if w not in stop_words:
            freq[w] = freq.get(w, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return [w[0] for w in sorted_words[:7]]


def build_json_schema(detected_sections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Transforms detected section dicts into complete structured objects following requirement schema.
    """
    structured_objects = []

    for sec in detected_sections:
        sec_num = str(sec["section_number"]).strip()
        title = str(sec["title"]).strip()
        page_num = int(sec["page_number"])
        orig_text = str(sec["original_text"]).strip()

        sec_id = f"section_{sec_num.lower()}"
        category = classify_legal_category(sec_num, title)
        summary = generate_faithful_summary(sec_num, title, orig_text)
        keywords = extract_keywords_from_section(title, orig_text)
        citation = f"Lands Act, 2021 (1964), Section {sec_num}"

        obj = {
            "id": sec_id,
            "act_name": ACT_NAME,
            "section_number": sec_num,
            "title": title,
            "page_number": page_num,
            "original_text": orig_text,
            "plain_summary": summary,
            "keywords": keywords,
            "legal_category": category,
            "citations": [citation]
        }
        structured_objects.append(obj)

    return structured_objects


def main():
    """Main execution entry point for build_json.py."""
    if not os.path.exists(INPUT_SECTIONS_JSON):
        from detect_sections import detect_sections_from_pages, INPUT_PAGES_JSON
        with open(INPUT_PAGES_JSON, "r", encoding="utf-8") as f:
            pages_data = json.load(f)
        detected_sections = detect_sections_from_pages(pages_data)
    else:
        with open(INPUT_SECTIONS_JSON, "r", encoding="utf-8") as f:
            detected_sections = json.load(f)

    structured_data = build_json_schema(detected_sections)

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    # Write land_act.json
    with open(OUTPUT_LAND_ACT_JSON, "w", encoding="utf-8") as f:
        json.dump(structured_data, f, indent=2, ensure_ascii=False)

    # Write metadata.json
    metadata = {
        "act_name": ACT_NAME,
        "total_sections": len(structured_data),
        "source_pdf": "LandAct.pdf",
        "categories": list(set(item["legal_category"] for item in structured_data)),
        "created_by": "BhumiSetu Knowledge Base Pipeline"
    }
    with open(OUTPUT_METADATA_JSON, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"[build_json] Successfully created {len(structured_data)} JSON objects in '{OUTPUT_LAND_ACT_JSON}'")
    print(f"[build_json] Metadata written to '{OUTPUT_METADATA_JSON}'")


if __name__ == "__main__":
    main()
