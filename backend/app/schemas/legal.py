"""
Pydantic schemas for Legal Sections and Knowledge Base metadata.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class LegalSectionSchema(BaseModel):
    id: str = Field(..., description="Unique section identifier (e.g. section_1)")
    act_name: str = Field(default="Lands Act, 2021 (1964)")
    section_number: str = Field(..., description="Section number (e.g. 1, 3A, 51E)")
    title: str = Field(..., description="Title of the section")
    page_number: int = Field(..., description="PDF Page number where section appears")
    original_text: str = Field(..., description="Original legal text")
    plain_summary: str = Field(..., description="Faithful plain English summary")
    keywords: List[str] = Field(default_factory=list, description="Keywords for search")
    legal_category: str = Field(..., description="Legal category classification")
    citations: List[str] = Field(default_factory=list, description="Formal citations")


class SectionSearchQuery(BaseModel):
    query: str = Field(..., description="Search query string")
    legal_category: Optional[str] = Field(default=None)
    top_k: int = Field(default=5, ge=1, le=50)


class SectionSearchResult(BaseModel):
    sections: List[LegalSectionSchema]
    total: int
