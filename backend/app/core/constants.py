"""
Constants for MIRA, Nepal's AI legal information platform.
"""

ACT_NAME = "Lands Act, 2021 (1964)"
COLLECTION_NAME = "land_act"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
VECTOR_SIZE = 384

LEGAL_CATEGORIES = [
    "Preliminary & Definitions",
    "Ceiling on Land Holding",
    "Land Classification & Survey",
    "Tenancy Rights & Protection",
    "Fixation of Rent",
    "Land Acquisition & Compensation",
    "Redistribution & Land Reform",
    "Duties & Obligations of Landowners/Tenants",
    "Offences, Penalties & Enforcement",
    "Procedures & Dispute Resolution",
    "Miscellaneous & Exemptions"
]

DEFAULT_PAGE_SIZE = 20
MAX_SEARCH_RESULTS = 10
SIMILARITY_THRESHOLD = 0.55

# Supported document types for OCR / Analysis
SUPPORTED_FILE_TYPES = [".pdf", ".png", ".jpg", ".jpeg", ".tiff"]
MAX_FILE_SIZE_MB = 15
