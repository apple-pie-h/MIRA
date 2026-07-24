"""
File save and read utilities.
"""

import os
import aiofiles
from fastapi import UploadFile
from app.core.logging import logger
from app.api.exceptions import LegalPlatformException


async def save_uploaded_file(file: UploadFile, destination_dir: str = "temp_uploads") -> str:
    """
    Saves an uploaded file to disk asynchronously.

    Args:
        file: FastAPI UploadFile object.
        destination_dir: Directory where file will be saved.

    Returns:
        str: Absolute or relative file path to the saved file.
    """
    os.makedirs(destination_dir, exist_ok=True)
    file_path = os.path.join(destination_dir, file.filename)

    try:
        async with aiofiles.open(file_path, "wb") as buffer:
            content = await file.read()
            await buffer.write(content)

        logger.info(f"Saved uploaded file to {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"Failed to save uploaded file: {e}")
        raise LegalPlatformException(f"File save error: {str(e)}", status_code=500)
