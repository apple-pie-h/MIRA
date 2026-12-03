"""
Pydantic schemas for File Upload and OCR endpoints.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    filename: str
    file_type: str
    file_size_bytes: int
    extracted_text: str
    page_count: int
    detected_sections: List[str] = Field(default_factory=list)
    summary: Optional[str] = None
    clarity_score: Optional[int] = None
    integrity_checks: List[Dict[str, Any]] = Field(default_factory=list)


class OCRRequest(BaseModel):
    extract_sections: bool = True
    generate_summary: bool = True
