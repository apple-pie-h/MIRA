"""
Pydantic schemas for Rights & Responsibilities Advisor and Procedure Roadmap Generator.
"""

from typing import List, Optional
from pydantic import BaseModel, Field
from app.schemas.chat import CitationDetail


class AdvisorRequest(BaseModel):
    user_situation: str = Field(..., description="User's scenario or query regarding land rights, tenancy, ceiling, etc.")
    user_role: Optional[str] = Field(default="Landowner", description="Role of the user (Landowner, Tenant, Purchaser, Legal Counsel)")


class RightsAndDutiesResponse(BaseModel):
    user_role: str
    rights: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    prohibitions: List[str] = Field(default_factory=list)
    applicable_sections: List[CitationDetail] = Field(default_factory=list)
    summary: str


class RoadmapStep(BaseModel):
    step_number: int
    title: str
    description: str
    required_documents: List[str] = Field(default_factory=list)
    concerned_office: Optional[str] = None
    legal_section_reference: Optional[str] = None


class ProcedureRoadmapResponse(BaseModel):
    title: str
    objective: str
    steps: List[RoadmapStep]
    document_checklist: List[str]
    concerned_authority: str
    relevant_sections: List[CitationDetail]
