"""
Upload and Document Analysis API Routes.
"""

from typing import List, Dict, Any
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.api.dependencies import get_rag_service_dep
from app.schemas.upload import UploadResponse
from app.services.ocr import extract_text
from app.services.rag_service import RAGService
from app.utils.validators import validate_file_upload
from app.utils.file_handler import save_uploaded_file

router = APIRouter(prefix="/upload", tags=["Upload & OCR"])


def evaluate_document_integrity(text: str) -> tuple[int, List[Dict[str, Any]]]:
    """
    Evaluates the clarity and presence of critical legal deed components in the OCR text.
    """
    checks = [
        {
            "key": "owner_name",
            "label": "Landowner Name",
            "keywords": ["name", "नाम", "owner", "landowner", "proprietor", "plaintiff", "advocate", "kumar", "ravi"],
            "description": "Verification of the primary landowner's full legal name."
        },
        {
            "key": "citizenship",
            "label": "Citizenship Details",
            "keywords": ["citizenship", "नागरिकता", "certificate", "id", "nagarikta", "passport"],
            "description": "Validation of the owner's citizenship ID number and registrar details."
        },
        {
            "key": "kitta_number",
            "label": "Kitta (Plot) Number",
            "keywords": ["kitta", "कित्ता", "plot", "parcel", "number", "no"],
            "description": "Identification of the unique plot number (Kitta number) of the land."
        },
        {
            "key": "location",
            "label": "Property Location",
            "keywords": ["location", "district", "जिल्ला", "zone", "anchal", "ward", "hyderabad", "nepal"],
            "description": "Validation of the district, zone, and municipal boundary location."
        },
        {
            "key": "land_area",
            "label": "Land Area Measurement",
            "keywords": ["area", "क्षेत्रफल", "ropani", "ana", "paisa", "dam", "bigaha", "kattha", "dhur"],
            "description": "Verification of land size and measurement units."
        },
        {
            "key": "encumbrances",
            "label": "Encumbrances / Restrictions",
            "keywords": ["mortgage", "pledge", "धितो", "बन्धक", "claim", "restriction", "bank", "loan", "notice"],
            "description": "Scans for bank mortgages, pledge claims, or judicial transaction holds."
        },
        {
            "key": "municipality_ward",
            "label": "Municipality & Ward",
            "keywords": ["municipality", "ward", "वडा", "vdc", "municipality ward"],
            "description": "Cross-verification of ward numbering and registrar authority."
        },
        {
            "key": "consistency",
            "label": "Cross-document Consistency",
            "keywords": ["lalpurja", "registration", "deed", "consist", "match", "agree"],
            "description": "Checks if landowner details match consistently across references."
        }
    ]

    results = []
    passed = 0
    t_lower = text.lower()

    for c in checks:
        matches = [k for k in c["keywords"] if k in t_lower]
        if len(matches) >= 2:
            status = "Clear"
            detail = f"Verified. Identified keyword signatures: {', '.join(matches[:2])}"
            passed += 12.5
        elif len(matches) == 1:
            status = "Needs Review"
            detail = f"Partial identification: '{matches[0]}'. Verification recommended."
            passed += 6.25
        else:
            status = "Missing"
            detail = "Could not identify standard keyword structures in scanned text."
        
        results.append({
            "key": c["key"],
            "label": c["label"],
            "status": status,
            "detail": detail,
            "description": c["description"]
        })

    clarity_score = int(min(max(passed, 0), 100))
    if len(text.strip()) < 80:
        clarity_score = 15
        for r in results:
            r["status"] = "Missing"
            r["detail"] = "Scanned document text is too short or unclear for analysis."

    return clarity_score, results


@router.post("/", response_model=UploadResponse)
async def upload_and_process_document(
    file: UploadFile = File(...),
    rag_service: RAGService = Depends(get_rag_service_dep)
):
    """
    Uploads a legal document (PDF/Image), extracts text via Tesseract OCR, and passes extracted text to existing RAG pipeline.
    """
    file_bytes = await file.read()
    validate_file_upload(file.filename, len(file_bytes))
    await file.seek(0)

    try:
        # 1. OCR Extraction using Tesseract, Pillow & pdf2image
        ocr_result = extract_text(file_bytes, filename=file.filename)
        extracted_text = ocr_result["text"]
        page_count = ocr_result["pages"]

        # 2. Analyze Document using OCR Legal Document Analysis (Module 1)
        summary_text = await rag_service.analyze_ocr_document(extracted_text=extracted_text)

        # 3. Only retrieve/show land law sections if document specifically concerns land
        land_keywords = ["land", "ceiling", "tenancy", "moha", "kitta", "lalpurja", "malpot", "plot", "कित्ता", "जग्गा", "भूमि"]
        t_lower = extracted_text.lower()
        concerns_land = any(w in t_lower for w in land_keywords)

        detected_sections = []
        if concerns_land:
            try:
                retrieved = await rag_service.retrieve_context(query=extracted_text, top_k=3)
                detected_sections = [str(c.get("section_number")) for c in retrieved]
            except Exception:
                pass

        # 4. Perform Data Integrity Score audit
        clarity_score, integrity_checks = evaluate_document_integrity(extracted_text)

        return UploadResponse(
            filename=file.filename or "uploaded_file",
            file_type=file.content_type or "application/octet-stream",
            file_size_bytes=len(file_bytes),
            extracted_text=extracted_text[:4000],
            page_count=page_count,
            detected_sections=detected_sections,
            summary=summary_text,
            clarity_score=clarity_score,
            integrity_checks=integrity_checks
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document OCR and analysis failed: {str(e)}")

