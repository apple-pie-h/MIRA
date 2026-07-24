"""
Legal Advisor & Procedure Generator API Routes.
"""

from fastapi import APIRouter, Depends
from app.api.dependencies import get_advisor_service_dep, get_roadmap_service_dep
from app.schemas.advisor import AdvisorRequest, RightsAndDutiesResponse, ProcedureRoadmapResponse
from app.services.advisor_service import AdvisorService
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/advisor", tags=["Rights Advisor & Procedure Generator"])


@router.post("/rights-and-duties", response_model=RightsAndDutiesResponse)
async def analyze_rights_and_duties(
    request: AdvisorRequest,
    advisor_service: AdvisorService = Depends(get_advisor_service_dep)
):
    """
    Analyzes legal rights, responsibilities, prohibitions, and applicable sections for a given scenario.
    """
    return await advisor_service.analyze_rights_and_duties(
        user_situation=request.user_situation,
        user_role=request.user_role or "Landowner"
    )


@router.post("/procedure-roadmap", response_model=ProcedureRoadmapResponse)
async def generate_procedure_roadmap(
    query: str,
    roadmap_service: RoadmapService = Depends(get_roadmap_service_dep)
):
    """
    Generates step-by-step procedure, required document checklist, and concerned authorities.
    """
    return await roadmap_service.generate_roadmap(query)
