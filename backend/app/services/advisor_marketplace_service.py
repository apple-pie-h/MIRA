import logging
from typing import List, Optional
from app.schemas.advisor_marketplace import LegalAdvisor

logger = logging.getLogger("bhumisetu")

# Fictional demonstration profiles only — not real or licensed legal professionals.
DEMO_NOTICE = (
    "Demo Profiles – These profiles are fictional and provided for demonstration purposes only. "
    "They do not represent real or verified legal professionals."
)

ADVISOR_DATASETS = [
    {
        "id": 1,
        "name": "Aarav Regmi (Demo)",
        "qualification": "Sample LL.B. Legal Studies Profile (Demo)",
        "specialization": "Land Disputes & Title Rights",
        "experience_years": 12,
        "district": "Kathmandu",
        "languages": ["Nepali", "English"],
        "rating": 4.9,
        "consultation_fee": "NPR 1,500 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000001 (Demo)",
        "email": "demo.advisor1@mira-demo.invalid",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon–Fri, 10:00 AM – 5:00 PM (Sample)",
        "bio": "Fictional demonstration profile illustrating land boundary, registration, and title-verification guidance workflows under Nepal's land legislation.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 2,
        "name": "Binita Gurung (Demo)",
        "qualification": "Sample B.A. LL.B. Academic Profile (Demo)",
        "specialization": "Inheritance & Property Partition",
        "experience_years": 8,
        "district": "Pokhara",
        "languages": ["Nepali", "Gurung", "English"],
        "rating": 4.8,
        "consultation_fee": "NPR 1,200 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000002 (Demo)",
        "email": "demo.advisor2@mira-demo.invalid",
        "consultation_mode": ["Online"],
        "availability": "Mon–Thu, 11:00 AM – 4:00 PM (Sample)",
        "bio": "Fictional demonstration profile showcasing ancestral property partition and family land division scenarios in Kaski.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 3,
        "name": "Chandra Manandhar (Demo)",
        "qualification": "Sample Land Law Research Profile (Demo)",
        "specialization": "Land Registration & Guthi Law",
        "experience_years": 15,
        "district": "Lalitpur",
        "languages": ["Nepali", "Newari", "English"],
        "rating": 4.9,
        "consultation_fee": "NPR 1,800 / session (Sample)",
        "availability_status": "Sample: By Appointment",
        "phone": "+977-000-000003 (Demo)",
        "email": "demo.advisor3@mira-demo.invalid",
        "consultation_mode": ["In-person"],
        "availability": "Tue–Fri, 9:00 AM – 3:00 PM (Sample)",
        "bio": "Fictional demonstration profile representing Guthi land records, historical tenancy documentation, and deed review examples in the Kathmandu Valley.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 4,
        "name": "Deepika Magar (Demo)",
        "qualification": "Sample LL.B. Demonstration Profile (Demo)",
        "specialization": "Tenancy (Moha) Rights",
        "experience_years": 7,
        "district": "Butwal",
        "languages": ["Nepali", "English"],
        "rating": 4.6,
        "consultation_fee": "NPR 1,000 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000004 (Demo)",
        "email": "demo.advisor4@mira-demo.invalid",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon–Fri, 10:00 AM – 6:00 PM (Sample)",
        "bio": "Fictional demonstration profile illustrating tenancy (Moha) division workflows and cultivator registration information.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 5,
        "name": "Eshan Jha (Demo)",
        "qualification": "Sample Property Law Studies Profile (Demo)",
        "specialization": "Land Encroachment & Survey Law",
        "experience_years": 11,
        "district": "Biratnagar",
        "languages": ["Nepali", "Maithili", "English"],
        "rating": 4.7,
        "consultation_fee": "NPR 1,400 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000005 (Demo)",
        "email": "demo.advisor5@mira-demo.invalid",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon–Wed, 12:00 PM – 5:00 PM (Sample)",
        "bio": "Fictional demonstration profile showcasing cadastral survey checks, boundary disputes, and encroachment resolution pathways.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 6,
        "name": "Firoz Limbu (Demo)",
        "qualification": "Sample Civic Law Demonstration Profile (Demo)",
        "specialization": "Land Revenue & Taxation",
        "experience_years": 9,
        "district": "Dharan",
        "languages": ["Nepali", "English"],
        "rating": 4.5,
        "consultation_fee": "NPR 1,100 / session (Sample)",
        "availability_status": "Sample: Limited Slots",
        "phone": "+977-000-000006 (Demo)",
        "email": "demo.advisor6@mira-demo.invalid",
        "consultation_mode": ["Online"],
        "availability": "Tue–Sat, 10:00 AM – 4:00 PM (Sample)",
        "bio": "Fictional demonstration profile for Malpot revenue procedures, land valuation examples, and tax clearance workflows.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 7,
        "name": "Gita Kurmi (Demo)",
        "qualification": "Sample LL.B. Academic Profile (Demo)",
        "specialization": "Agricultural Land & Tenancy",
        "experience_years": 10,
        "district": "Nepalgunj",
        "languages": ["Nepali", "Awadhi", "English"],
        "rating": 4.7,
        "consultation_fee": "NPR 1,000 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000007 (Demo)",
        "email": "demo.advisor7@mira-demo.invalid",
        "consultation_mode": ["In-person"],
        "availability": "Sun–Thu, 10:00 AM – 5:00 PM (Sample)",
        "bio": "Fictional demonstration profile highlighting agricultural tenancy (Kut) rent rules and ceiling exemptions under the Lands Act.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 8,
        "name": "Hemant Lama (Demo)",
        "qualification": "Sample Deed & Registry Studies Profile (Demo)",
        "specialization": "Land Transfer & Document Verification",
        "experience_years": 6,
        "district": "Chitwan",
        "languages": ["Nepali", "English"],
        "rating": 4.4,
        "consultation_fee": "NPR 900 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000008 (Demo)",
        "email": "demo.advisor8@mira-demo.invalid",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon–Fri, 9:00 AM – 5:00 PM (Sample)",
        "bio": "Fictional demonstration profile illustrating Lalpurja verification checklists and deed transfer (Rajinama) steps.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 9,
        "name": "Ishita Acharya (Demo)",
        "qualification": "Sample Land Reform Policy Profile (Demo)",
        "specialization": "Ceiling Limit & Land Acquisition",
        "experience_years": 14,
        "district": "Kathmandu",
        "languages": ["Nepali", "English"],
        "rating": 4.8,
        "consultation_fee": "NPR 2,000 / session (Sample)",
        "availability_status": "Sample: By Appointment",
        "phone": "+977-000-000009 (Demo)",
        "email": "demo.advisor9@mira-demo.invalid",
        "consultation_mode": ["Online"],
        "availability": "Wed–Fri, 1:00 PM – 6:00 PM (Sample)",
        "bio": "Fictional demonstration profile showcasing statutory ceiling limit rules, excess land declarations, and acquisition compensation concepts.",
        "profile_image": "",
        "is_demo": True,
    },
    {
        "id": 10,
        "name": "Jeevan Pun (Demo)",
        "qualification": "Sample LL.B. Demonstration Profile (Demo)",
        "specialization": "Land Partition Disputes",
        "experience_years": 5,
        "district": "Pokhara",
        "languages": ["Nepali", "Gurung"],
        "rating": 4.3,
        "consultation_fee": "NPR 850 / session (Sample)",
        "availability_status": "Sample: Available",
        "phone": "+977-000-000010 (Demo)",
        "email": "demo.advisor10@mira-demo.invalid",
        "consultation_mode": ["In-person"],
        "availability": "Mon–Fri, 10:00 AM – 4:00 PM (Sample)",
        "bio": "Fictional demonstration profile illustrating partition splits and local boundary coordination procedures.",
        "profile_image": "",
        "is_demo": True,
    },
]


class AdvisorMarketplaceService:
    """
    Service querying fictional demonstration advisor profiles with filtering and sorting.
    """

    def query_advisors(
        self,
        district: Optional[str] = None,
        language: Optional[str] = None,
        specialization: Optional[str] = None,
        mode: Optional[str] = None
    ) -> List[LegalAdvisor]:
        """
        Queries and filters fictional demo advisor profiles in-memory.
        """
        advisors = [dict(a) for a in ADVISOR_DATASETS]

        if district:
            logger.info(f"Filter: district={district}")
            advisors = [a for a in advisors if a["district"].lower() == district.lower()]

        if language:
            logger.info(f"Filter: language={language}")
            advisors = [a for a in advisors if any(language.lower() in lang.lower() for lang in a["languages"])]

        if specialization:
            logger.info(f"Filter: specialization={specialization}")
            advisors = [
                a for a in advisors
                if specialization.lower() in a["specialization"].lower() or specialization.lower() in a["bio"].lower()
            ]

        if mode:
            logger.info(f"Filter: mode={mode}")
            advisors = [a for a in advisors if any(mode.lower() in m.lower() for m in a["consultation_mode"])]

        advisors.sort(key=lambda x: (-x["rating"], -x["experience_years"]))
        logger.info(f"Returning {len(advisors)} fictional demo advisor profiles")
        return [LegalAdvisor(**a) for a in advisors]


def get_advisor_service() -> AdvisorMarketplaceService:
    """Factory dependency for AdvisorMarketplaceService."""
    return AdvisorMarketplaceService()
