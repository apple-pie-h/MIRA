"""
Legal Sections & Knowledge Base API Routes.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.dependencies import get_legal_service_dep, get_citation_service_dep
from app.schemas.legal import LegalSectionSchema, SectionSearchResult
from app.schemas.chat import CitationDetail
from app.services.legal_service import LegalService
from app.services.citation_service import CitationService
from app.core.constants import LEGAL_CATEGORIES

router = APIRouter(prefix="/legal", tags=["Legal Knowledge Base"])


@router.get("/sections", response_model=List[LegalSectionSchema])
async def list_all_sections(
    category: Optional[str] = Query(None, description="Filter by legal category"),
    legal_service: LegalService = Depends(get_legal_service_dep)
):
    """
    Returns all legal sections from Nepal's Lands Act, optionally filtered by category.
    """
    if category:
        return legal_service.filter_by_category(category)
    return legal_service.get_all_sections()


@router.get("/sections/{section_number}", response_model=LegalSectionSchema)
async def get_section_by_number(
    section_number: str,
    legal_service: LegalService = Depends(get_legal_service_dep)
):
    """
    Gets details of a specific legal section by section number (e.g. '1', '7', '25').
    """
    sec = legal_service.get_section_by_number(section_number)
    if not sec:
        raise HTTPException(status_code=404, detail=f"Legal Section '{section_number}' not found.")
    return sec


@router.get("/categories", response_model=List[str])
async def get_legal_categories():
    """
    Returns available legal category classifications.
    """
    return LEGAL_CATEGORIES


@router.get("/search", response_model=SectionSearchResult)
async def search_legal_sections(
    q: str = Query(..., min_length=1, description="Search keyword or phrase"),
    top_k: int = Query(10, ge=1, le=50),
    legal_service: LegalService = Depends(get_legal_service_dep)
):
    """
    Performs keyword search across titles, summaries, and original text of sections.
    """
    results = legal_service.search_sections_text(q, top_k=top_k)
    return SectionSearchResult(sections=results, total=len(results))


@router.post("/citations/verify", response_model=List[CitationDetail])
async def verify_citations(
    section_numbers: List[str],
    citation_service: CitationService = Depends(get_citation_service_dep)
):
    """
    Verifies list of section numbers and returns verified citations with metadata.
    """
    return citation_service.get_citations_for_sections(section_numbers)
