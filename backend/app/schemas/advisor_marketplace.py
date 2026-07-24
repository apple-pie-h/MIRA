from typing import List
from pydantic import BaseModel, Field


class LegalAdvisor(BaseModel):
    """
    Pydantic schema representing a mock legal advisor.
    """
    id: int = Field(..., description="Unique advisor identifier")
    name: str = Field(..., description="Advisor full name")
    specialization: str = Field(..., description="Area of expertise")
    experience_years: int = Field(..., description="Years of active practice")
    district: str = Field(..., description="District in Nepal")
    languages: List[str] = Field(..., description="Supported languages")
    rating: float = Field(..., description="User review score")
    phone: str = Field(..., description="Contact telephone number")
    email: str = Field(..., description="Contact email address")
    consultation_mode: List[str] = Field(..., description="Available consultation modes: Online or In-person")
    availability: str = Field(..., description="Availability days")
    bio: str = Field(..., description="Short profile biography")
    profile_image: str = Field(..., description="Static path/URL of advisor photo")
