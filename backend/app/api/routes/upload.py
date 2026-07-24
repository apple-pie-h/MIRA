"""
Upload and Document Analysis API Routes.
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.api.dependencies import get_rag_service_dep
from app.schemas.upload import UploadResponse
from app.services.ocr import extract_text
from app.services.rag_service import RAGService
from app.utils.validators import validate_file_upload
from app.utils.file_handler import save_uploaded_file

router = APIRouter(prefix="/upload", tags=["Upload & OCR"])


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

        # 2. Pass extracted text to existing RAG Pipeline
        rag_response = await rag_service.answer_query(query=extracted_text)
        detected_sections = [c.section_number for c in rag_response.citations]

        return UploadResponse(
            filename=file.filename or "uploaded_file",
            file_type=file.content_type or "application/octet-stream",
            file_size_bytes=len(file_bytes),
            extracted_text=extracted_text[:4000],
            page_count=page_count,
            detected_sections=detected_sections,
            summary=rag_response.answer
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document OCR and analysis failed: {str(e)}")

