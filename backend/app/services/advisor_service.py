"""
Rights & Responsibilities Legal Advisor Service.
"""

from typing import List
from app.schemas.advisor import RightsAndDutiesResponse
from app.schemas.chat import CitationDetail
from app.services.legal_service import get_legal_service


class AdvisorService:
    """
    Service providing legal advice breakdown on rights, duties, and prohibitions.
    """

    def __init__(self):
        self.legal_service = get_legal_service()

    async def analyze_rights_and_duties(
        self,
        user_situation: str,
        user_role: str = "Landowner"
    ) -> RightsAndDutiesResponse:
        """
        Analyzes rights, obligations, and prohibitions for a given scenario and role.

        Args:
            user_situation: Description of user scenario.
            user_role: User role (Landowner, Tenant, Purchaser).

        Returns:
            RightsAndDutiesResponse: Categorized breakdown of rights, duties, and applicable sections.
        """
        role_lower = user_role.lower()
        situation_lower = user_situation.lower()

        citations: List[CitationDetail] = []

        if "tenant" in role_lower or "tenancy" in situation_lower:
            sec25 = self.legal_service.get_section_by_number("25")
            sec26 = self.legal_service.get_section_by_number("26")
            sec33 = self.legal_service.get_section_by_number("33")

            for s in [sec25, sec26, sec33]:
                if s:
                    citations.append(CitationDetail(
                        section_number=s.section_number,
                        title=s.title,
                        page_number=s.page_number,
                        legal_category=s.legal_category,
                        original_text=s.original_text[:200]
                    ))

            return RightsAndDutiesResponse(
                user_role="Tenant",
                rights=[
                    "Right to cultivate land securely without unlawful eviction (Section 25)",
                    "Right to claim statutory ceiling on Kut rent (max 50% main crop) (Section 33)",
                    "Right to pass tenancy rights to legal heir upon death (Section 26)",
                    "Right to obtain official written receipt upon rent payment"
                ],
                responsibilities=[
                    "Duty to cultivate land using personal/family labor diligently",
                    "Duty to pay agreed Kut rent within prescribed statutory timeframe",
                    "Duty to inform landowner of crop damage or natural disasters promptly"
                ],
                prohibitions=[
                    "Prohibition on subletting tenancy land to third parties",
                    "Prohibition on keeping land uncultivated for more than one year without valid cause",
                    "Prohibition on altering land nature permanently without landowner consent"
                ],
                applicable_sections=citations,
                summary="As a tenant under the Lands Act, 2021, your cultivation rights are protected against arbitrary eviction, provided you pay statutory rent and cultivate the land directly."
            )

        # Default Landowner legal rights & duties analysis
        sec7 = self.legal_service.get_section_by_number("7")
        sec13 = self.legal_service.get_section_by_number("13")

        for s in [sec7, sec13]:
            if s:
                citations.append(CitationDetail(
                    section_number=s.section_number,
                    title=s.title,
                    page_number=s.page_number,
                    legal_category=s.legal_category,
                    original_text=s.original_text[:200]
                ))

        return RightsAndDutiesResponse(
            user_role="Landowner",
            rights=[
                "Right to hold land up to the statutory ceiling limit (Section 7)",
                "Right to collect statutory Kut rent from tenant",
                "Right to receive government compensation if land is acquired for ceiling redistribution (Section 19)"
            ],
            responsibilities=[
                "Duty to submit accurate land inventory details across all districts (Section 13)",
                "Duty to issue official written receipts for all rent received from tenants",
                "Duty to pay regular land revenue (Malpot) to the government"
            ],
            prohibitions=[
                "Prohibition on holding land in excess of statutory ceiling limit",
                "Prohibition on unlawfully evicting registered tenants",
                "Prohibition on demanding rent higher than statutory ceiling rates"
            ],
            applicable_sections=citations,
            summary="Landowners are entitled to full title and rent within legal limits, but must strictly adhere to ceiling declarations and tenancy protections."
        )


def get_advisor_service() -> AdvisorService:
    """Factory dependency for AdvisorService."""
    return AdvisorService()
