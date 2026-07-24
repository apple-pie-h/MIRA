"""
Procedure Generator and Document Checklist Service.
"""

from typing import List
from app.schemas.advisor import ProcedureRoadmapResponse, RoadmapStep
from app.schemas.chat import CitationDetail
from app.services.legal_service import get_legal_service


class RoadmapService:
    """
    Service for constructing land transaction, ceiling exemption, and tenancy registration procedures.
    """

    def __init__(self):
        self.legal_service = get_legal_service()

    async def generate_roadmap(self, user_query: str) -> ProcedureRoadmapResponse:
        """
        Generates step-by-step legal procedure and document checklist based on query topic.

        Args:
            user_query: Description of process desired (e.g., 'tenancy registration', 'ceiling inventory').

        Returns:
            ProcedureRoadmapResponse: Structured roadmap with steps, checklist, authority, and citations.
        """
        query_lower = user_query.lower()

        if "tenancy" in query_lower or "tenant" in query_lower:
            return self._tenancy_registration_roadmap()
        elif "ceiling" in query_lower or "inventory" in query_lower:
            return self._ceiling_declaration_roadmap()
        elif "rent" in query_lower or "kut" in query_lower:
            return self._rent_fixation_roadmap()
        else:
            return self._default_land_procedure_roadmap(user_query)

    def _tenancy_registration_roadmap(self) -> ProcedureRoadmapResponse:
        sec25 = self.legal_service.get_section_by_number("25")
        sec26 = self.legal_service.get_section_by_number("26")
        sec30 = self.legal_service.get_section_by_number("30")

        citations = []
        for s in [sec25, sec26, sec30]:
            if s:
                citations.append(CitationDetail(
                    section_number=s.section_number,
                    title=s.title,
                    page_number=s.page_number,
                    legal_category=s.legal_category,
                    original_text=s.original_text[:200]
                ))

        steps = [
            RoadmapStep(
                step_number=1,
                title="Verify Cultivation & Eligibility",
                description="Confirm that the peasant actively cultivates the land by self or family labor under agreed terms.",
                required_documents=["Proof of Tilling/Cultivation", "Citizenship Certificate"],
                concerned_office="Local Land Revenue Office (Malpot Karyalaya)",
                legal_section_reference="Section 25"
            ),
            RoadmapStep(
                step_number=2,
                title="Submit Inventory & Tenancy Application",
                description="Submit prescribed application form along with land details and landlord agreement/receipts.",
                required_documents=["Landowner Lalpurja (copy)", "Rent Receipts (if available)", "Application Form"],
                concerned_office="District Land Reform Office",
                legal_section_reference="Section 30"
            ),
            RoadmapStep(
                step_number=3,
                title="Field Verification & Entry into Record",
                description="Prescribed authority verifies field possession and enters tenant name into official tenancy record.",
                required_documents=["Field Verification Report", "Local Ward Recommendation"],
                concerned_office="Land Revenue Office / Ward Office",
                legal_section_reference="Section 26"
            )
        ]

        return ProcedureRoadmapResponse(
            title="Tenancy Right Certificate Procedure",
            objective="Procedure to formalize and secure tenancy rights under Nepal Lands Act",
            steps=steps,
            document_checklist=[
                "Citizenship Certificate of Tenant",
                "Copy of Landowner Registration Certificate (Lalpurja)",
                "Proof of Rent Payment / Tilling Evidence",
                "Ward Office Recommendation Letter",
                "Prescribed Application Form"
            ],
            concerned_authority="District Land Revenue Office (Malpot Office)",
            relevant_sections=citations
        )

    def _ceiling_declaration_roadmap(self) -> ProcedureRoadmapResponse:
        sec7 = self.legal_service.get_section_by_number("7")
        sec13 = self.legal_service.get_section_by_number("13")
        sec15 = self.legal_service.get_section_by_number("15")

        citations = []
        for s in [sec7, sec13, sec15]:
            if s:
                citations.append(CitationDetail(
                    section_number=s.section_number,
                    title=s.title,
                    page_number=s.page_number,
                    legal_category=s.legal_category,
                    original_text=s.original_text[:200]
                ))

        steps = [
            RoadmapStep(
                step_number=1,
                title="Determine Total Family Land Holding",
                description="Calculate total land owned across all districts in Nepal by self, spouse, and minor children.",
                required_documents=["Land Title Certificates across all districts"],
                concerned_office="Landowner Self-Assessment",
                legal_section_reference="Section 7"
            ),
            RoadmapStep(
                step_number=2,
                title="Submit Land Inventory (Terij)",
                description="Submit single inventory of all lands to designated District Land Office within prescribed deadline.",
                required_documents=["Prescribed Inventory Form", "Copies of Lalpurja", "Tax Receipts"],
                concerned_office="District Land Reform / Revenue Office",
                legal_section_reference="Section 13"
            ),
            RoadmapStep(
                step_number=3,
                title="Surrender Excess Land & Claim Compensation",
                description="Surrender land exceeding statutory ceiling limit; authority calculates legal compensation.",
                required_documents=["Surrender Application", "Valuation Records"],
                concerned_office="Land Reform Committee",
                legal_section_reference="Section 15"
            )
        ]

        return ProcedureRoadmapResponse(
            title="Land Ceiling Inventory Submission & Exemption Procedure",
            objective="Compliance procedure for land ceiling limits under Section 7 & 13",
            steps=steps,
            document_checklist=[
                "Citizenship Certificates of Family Members",
                "All Land Ownership Certificates (Lalpurja)",
                "Latest Land Revenue Payment Receipts",
                "Official Inventory Declaration Form"
            ],
            concerned_authority="Land Reform Office / Ministry of Land Management",
            relevant_sections=citations
        )

    def _rent_fixation_roadmap(self) -> ProcedureRoadmapResponse:
        sec33 = self.legal_service.get_section_by_number("33")
        sec35 = self.legal_service.get_section_by_number("35")

        citations = []
        for s in [sec33, sec35]:
            if s:
                citations.append(CitationDetail(
                    section_number=s.section_number,
                    title=s.title,
                    page_number=s.page_number,
                    legal_category=s.legal_category,
                    original_text=s.original_text[:200]
                ))

        steps = [
            RoadmapStep(
                step_number=1,
                title="Determine Statutory Ceiling on Kut Rent",
                description="Calculate rent limit (max 50% of annual main crop production or prescribed regional rate).",
                required_documents=["Tenancy Certificate", "Crop Yield Details"],
                concerned_office="Local Land Office / Tenant Union",
                legal_section_reference="Section 33"
            ),
            RoadmapStep(
                step_number=2,
                title="Tender Rent & Obtain Official Receipt",
                description="Pay rent within prescribed time after harvest and obtain written receipt from landowner.",
                required_documents=["Rent Payment Voucher", "Receipt Form"],
                concerned_office="Landowner / Village Office Deposit",
                legal_section_reference="Section 33"
            )
        ]

        return ProcedureRoadmapResponse(
            title="Kut Rent Payment & Remission Procedure",
            objective="Standard procedure for determining, paying, or seeking remission on agricultural rent",
            steps=steps,
            document_checklist=[
                "Tenant Identification Certificate",
                "Receipt of Previous Rent Payments",
                "Crop Loss Certificate (if claiming remission under Section 35)"
            ],
            concerned_authority="Local Ward Office / Land Revenue Office",
            relevant_sections=citations
        )

    def _default_land_procedure_roadmap(self, query: str) -> ProcedureRoadmapResponse:
        return ProcedureRoadmapResponse(
            title=f"Legal Procedure for '{query}'",
            objective="Standard legal procedure under Nepal's Lands Act, 2021 (1964)",
            steps=[
                RoadmapStep(
                    step_number=1,
                    title="Legal Consultation & Verification",
                    description="Consult relevant sections of the Lands Act to identify statutory requirements.",
                    required_documents=["Citizenship Certificate", "Property Documents"],
                    concerned_office="Land Revenue Office",
                    legal_section_reference="Section 1"
                ),
                RoadmapStep(
                    step_number=2,
                    title="Document Submission",
                    description="File formal application with relevant local land authority.",
                    required_documents=["Application Form", "Land Certificate Copy"],
                    concerned_office="District Land Office",
                    legal_section_reference="Section 52"
                )
            ],
            document_checklist=[
                "Nepali Citizenship Certificate",
                "Land Ownership Registration Certificate (Lalpurja)",
                "Recent Land Revenue Payment Receipt"
            ],
            concerned_authority="District Land Revenue Office (Malpot Karyalaya)",
            relevant_sections=[]
        )


def get_roadmap_service() -> RoadmapService:
    """Factory dependency for RoadmapService."""
    return RoadmapService()
