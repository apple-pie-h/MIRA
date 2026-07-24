from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from app.schemas.advisor_marketplace import LegalAdvisor
from app.services.advisor_marketplace_service import get_advisor_service, AdvisorMarketplaceService

router = APIRouter(prefix="/advisor", tags=["Advisor Marketplace"])


@router.get("/", response_model=List[LegalAdvisor])
async def list_advisors(
    district: Optional[str] = Query(None, description="Filter advisors by district"),
    language: Optional[str] = Query(None, description="Filter advisors by supported language"),
    specialization: Optional[str] = Query(None, description="Filter advisors by area of specialization"),
    mode: Optional[str] = Query(None, description="Filter advisors by consultation mode (Online or In-person)"),
    service: AdvisorMarketplaceService = Depends(get_advisor_service)
):
    """
    Returns available legal advisors specializing in Nepal land-related matters.

    **Note:** This endpoint currently serves mock data for demonstration purposes.
    """
    return service.query_advisors(
        district=district,
        language=language,
        specialization=specialization,
        mode=mode
    )
