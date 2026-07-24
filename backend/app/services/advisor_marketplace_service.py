import logging
from typing import List, Optional
from app.schemas.advisor_marketplace import LegalAdvisor

logger = logging.getLogger("bhumisetu")

# Realistic mock dataset of 10 legal advisors specializing in Nepal Land Law
ADVISOR_DATASETS = [
    {
        "id": 1,
        "name": "Adv. Sushil Sharma",
        "specialization": "Land Disputes & Title Rights",
        "experience_years": 12,
        "district": "Kathmandu",
        "languages": ["Nepali", "English"],
        "rating": 4.9,
        "phone": "+977-9851012345",
        "email": "sushil.sharma@example.com",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon-Fri (10 AM - 5 PM)",
        "bio": "Experienced legal practitioner specializing in boundary disputes, land registration, inheritance, and property partition under the Civil Code and Lands Act.",
        "profile_image": "/static/advisors/advisor1.jpg"
    },
    {
        "id": 2,
        "name": "Adv. Pragati Karki",
        "specialization": "Inheritance & Property Partition",
        "experience_years": 8,
        "district": "Pokhara",
        "languages": ["Nepali", "Gurung", "English"],
        "rating": 4.8,
        "phone": "+977-9846054321",
        "email": "pragati.karki@example.com",
        "consultation_mode": ["Online"],
        "availability": "Mon-Thu (11 AM - 4 PM)",
        "bio": "Specialist in family land division, ancestral property claim settlements, and land inheritance procedures in the Kaski district.",
        "profile_image": "/static/advisors/advisor2.jpg"
    },
    {
        "id": 3,
        "name": "Adv. Ramesh Bajracharya",
        "specialization": "Land Registration & Guthi Law",
        "experience_years": 15,
        "district": "Lalitpur",
        "languages": ["Nepali", "Newari", "English"],
        "rating": 4.9,
        "phone": "+977-9803123456",
        "email": "ramesh.bajra@example.com",
        "consultation_mode": ["In-person"],
        "availability": "Tue-Fri (9 AM - 3 PM)",
        "bio": "Expert on historical land tenancy issues, Guthi land claims, and property deeds verification in the Kathmandu Valley.",
        "profile_image": "/static/advisors/advisor3.jpg"
    },
    {
        "id": 4,
        "name": "Adv. Samikshya Thapa",
        "specialization": "Tenancy (Moha) Rights",
        "experience_years": 7,
        "district": "Butwal",
        "languages": ["Nepali", "English"],
        "rating": 4.6,
        "phone": "+977-9818011223",
        "email": "samikshya.t@example.com",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon-Fri (10 AM - 6 PM)",
        "bio": "Advocate representing farmers and landowners in tenancy (Moha) division disputes and land registration applications.",
        "profile_image": "/static/advisors/advisor4.jpg"
    },
    {
        "id": 5,
        "name": "Adv. Binod Chaudhary",
        "specialization": "Land Encroachment & Survey Law",
        "experience_years": 11,
        "district": "Biratnagar",
        "languages": ["Nepali", "Maithili", "English"],
        "rating": 4.7,
        "phone": "+977-9852098765",
        "email": "binod.chaudhary@example.com",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon-Wed (12 PM - 5 PM)",
        "bio": "Focuses on boundary disputes, mapping/survey challenges, and land encroachment litigation in eastern Nepal.",
        "profile_image": "/static/advisors/advisor5.jpg"
    },
    {
        "id": 6,
        "name": "Adv. Deepa Rai",
        "specialization": "Land Revenue & Taxation",
        "experience_years": 9,
        "district": "Dharan",
        "languages": ["Nepali", "English"],
        "rating": 4.5,
        "phone": "+977-9842511223",
        "email": "deepa.rai@example.com",
        "consultation_mode": ["Online"],
        "availability": "Tue-Sat (10 AM - 4 PM)",
        "bio": "Provides expert advice on land valuation, capital gains tax on land transfers, and land revenue office (Malpot) procedures.",
        "profile_image": "/static/advisors/advisor6.jpg"
    },
    {
        "id": 7,
        "name": "Adv. Muhammad Ansari",
        "specialization": "Agricultural Land & Tenancy",
        "experience_years": 10,
        "district": "Nepalgunj",
        "languages": ["Nepali", "Awadhi", "Urdu", "English"],
        "rating": 4.7,
        "phone": "+977-9858033445",
        "email": "ansari.law@example.com",
        "consultation_mode": ["In-person"],
        "availability": "Sun-Thu (10 AM - 5 PM)",
        "bio": "Advises on agricultural land tenancy rights, crop sharing (Kut) disputes, and ceiling limit exemptions under the Lands Act.",
        "profile_image": "/static/advisors/advisor7.jpg"
    },
    {
        "id": 8,
        "name": "Adv. Sunita Shrestha",
        "specialization": "Land Transfer & Document Verification",
        "experience_years": 6,
        "district": "Chitwan",
        "languages": ["Nepali", "English"],
        "rating": 4.4,
        "phone": "+977-9845012345",
        "email": "sunita.shrestha@example.com",
        "consultation_mode": ["Online", "In-person"],
        "availability": "Mon-Fri (9 AM - 5 PM)",
        "bio": "Assists with verifying land ownership certificates (Lalpurja), deed transfers (Rajinama), and property title insurance validation.",
        "profile_image": "/static/advisors/advisor8.jpg"
    },
    {
        "id": 9,
        "name": "Adv. Keshav Bhattarai",
        "specialization": "Ceiling Limit & Land Acquisition",
        "experience_years": 14,
        "district": "Kathmandu",
        "languages": ["Nepali", "English"],
        "rating": 4.8,
        "phone": "+977-9851099887",
        "email": "keshav.law@example.com",
        "consultation_mode": ["Online"],
        "availability": "Wed-Fri (1 PM - 6 PM)",
        "bio": "Advises corporate and individual clients on legal upper ceiling limits, government acquisition compensation, and land reforms.",
        "profile_image": "/static/advisors/advisor9.jpg"
    },
    {
        "id": 10,
        "name": "Adv. Anjali Gurung",
        "specialization": "Land Partition Disputes",
        "experience_years": 5,
        "district": "Pokhara",
        "languages": ["Nepali", "Gurung"],
        "rating": 4.3,
        "phone": "+977-9806144556",
        "email": "anjali.gurung@example.com",
        "consultation_mode": ["In-person"],
        "availability": "Mon-Fri (10 AM - 4 PM)",
        "bio": "Local practitioner representing clients in land partitioning, border disputes, and ancestral inheritance splits.",
        "profile_image": "/static/advisors/advisor10.jpg"
    }
]


class AdvisorMarketplaceService:
    """
    Service coordinating legal advisor marketplace dataset query filters and sorting.
    """

    def query_advisors(
        self,
        district: Optional[str] = None,
        language: Optional[str] = None,
        specialization: Optional[str] = None,
        mode: Optional[str] = None
    ) -> List[LegalAdvisor]:
        """
        Queries and filters advisors from the mock dataset in-memory.
        Can easily be updated to run SQL queries against PostgreSQL tables in the future.
        """
        # FUTURE ROADMAP TODOs:
        # TODO: Consultation booking implementation
        # TODO: Appointment scheduling
        # TODO: Lawyer verification and credentials vetting
        # TODO: Case management workflow integration
        # TODO: Payment gateway integration (e.g. eSewa, Khalti, ConnectIPS)
        # TODO: AI-generated case summary sharing between assistant and lawyer
        # TODO: Chat between client and lawyer

        advisors = ADVISOR_DATASETS.copy()

        # Apply filtering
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

        # Sorting: Sort by rating (descending), then experience_years (descending)
        advisors.sort(key=lambda x: (-x["rating"], -x["experience_years"]))

        # Logging count
        logger.info(f"Returning {len(advisors)} mock advisors")

        # Convert to Pydantic objects
        return [LegalAdvisor(**a) for a in advisors]


def get_advisor_service() -> AdvisorMarketplaceService:
    """Factory dependency for AdvisorMarketplaceService."""
    return AdvisorMarketplaceService()
