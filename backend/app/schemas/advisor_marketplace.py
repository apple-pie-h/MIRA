from typing import List, Optional
from pydantic import BaseModel, Field


class LegalAdvisor(BaseModel):
    """
    Pydantic schema representing a fictional demonstration advisor profile.
    """
    id: int = Field(..., description="Unique demo profile identifier")
    name: str = Field(..., description="Fictional demo profile name")
    qualification: str = Field(..., description="Sample educational/demonstration qualification")
    specialization: str = Field(..., description="Sample area of focus")
    experience_years: int = Field(..., description="Sample years of experience")
    district: str = Field(..., description="Sample district in Nepal")
    languages: List[str] = Field(..., description="Supported languages")
    rating: float = Field(..., description="Sample demonstration rating")
    consultation_fee: str = Field(..., description="Sample consultation fee")
    availability_status: str = Field(..., description="Sample availability status")
    phone: str = Field(..., description="Fictional placeholder phone (demo only)")
    email: str = Field(..., description="Fictional placeholder email (demo only)")
    consultation_mode: List[str] = Field(..., description="Sample consultation modes: Online or In-person")
    availability: str = Field(..., description="Sample availability schedule")
    bio: str = Field(..., description="Short fictional profile summary")
    profile_image: Optional[str] = Field(default=None, description="Fictional avatar identifier or SVG placeholder")
    is_demo: bool = Field(default=True, description="Marks profile as fictional demonstration data")
