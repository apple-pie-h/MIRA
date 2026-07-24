"""
Validation utilities for inputs and file uploads.
"""

import os
from app.core.constants import SUPPORTED_FILE_TYPES, MAX_FILE_SIZE_MB
from app.api.exceptions import LegalPlatformException


def validate_file_upload(filename: str, file_size_bytes: int) -> None:
    """
    Validates file extension and size.

    Args:
        filename: Name of the uploaded file.
        file_size_bytes: Size of the file in bytes.

    Raises:
        LegalPlatformException: If validation fails.
    """
    ext = os.path.splitext(filename)[1].lower()

    if ext not in SUPPORTED_FILE_TYPES:
        raise LegalPlatformException(
            message=f"Unsupported file type '{ext}'. Supported formats: {', '.join(SUPPORTED_FILE_TYPES)}",
            status_code=400
        )

    max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    if file_size_bytes > max_bytes:
        raise LegalPlatformException(
            message=f"File size exceeds maximum limit of {MAX_FILE_SIZE_MB}MB",
            status_code=400
        )


def validate_section_number(sec_num: str) -> str:
    """
    Sanitizes and validates section number strings.

    Args:
        sec_num: Raw section string.

    Returns:
        str: Standardized section number string.
    """
    clean = sec_num.strip().upper()
    if not clean:
        raise LegalPlatformException("Section number cannot be empty.", status_code=400)
    return clean
