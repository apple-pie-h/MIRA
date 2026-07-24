"""
OCR Extraction Module using Tesseract OCR, Pillow, and pdf2image.
"""

import os
import io
import time
from typing import Dict, Any, Union, Optional, List, BinaryIO
from PIL import Image
import pytesseract
from fastapi import HTTPException, UploadFile
from app.core.config import settings
from app.core.logging import logger
from app.services.ocr.preprocess import preprocess_image

# Optional PDF rendering import with fallback
try:
    from pdf2image import convert_from_bytes, convert_from_path
    HAS_PDF2IMAGE = True
except ImportError:
    HAS_PDF2IMAGE = False

try:
    import fitz  # PyMuPDF fallback for PDF page rendering
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False


import shutil
import platform

class OCRAvailabilityException(HTTPException):
    """Exception raised when Tesseract OCR is unavailable or not found."""
    def __init__(
        self,
        reason: str = "Tesseract executable not found",
        solution: str = "Install Tesseract OCR or configure TESSERACT_PATH",
        searched_locations: Optional[List[str]] = None,
        status_code: int = 500
    ):
        super().__init__(status_code=status_code, detail=reason)
        self.reason = reason
        self.solution = solution
        self.searched_locations = searched_locations or []

# Global variables indicating detection status
_tesseract_available: bool = False
_tesseract_version: Optional[str] = None
_tesseract_resolved_path: Optional[str] = None
_searched_locations: List[str] = []

def ensure_tesseract_path_in_env() -> None:
    """If .env does not contain TESSERACT_PATH, generate it automatically with comments."""
    env_paths = [
        os.path.abspath(".env"),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env")),
    ]
    for env_path in env_paths:
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    content = f.read()
                if "TESSERACT_PATH" not in content:
                    logger.info("TESSERACT_PATH not found in .env. Automatically generating it with comments.")
                    with open(env_path, "a", encoding="utf-8") as f:
                        f.write(
                            "\n# TESSERACT_PATH configuration (Auto-generated)\n"
                            "# Uncomment and edit if Tesseract is not in your system PATH\n"
                            "# TESSERACT_PATH=/usr/bin/tesseract\n"
                        )
                    break
            except Exception as e:
                logger.warning(f"Failed to auto-update .env with TESSERACT_PATH at {env_path}: {e}")

def get_tesseract_path() -> Optional[str]:
    """
    Resolves the path to the Tesseract executable using settings/env, system path, or default fallbacks.
    Also tracks all locations searched for debug/exception diagnostics.
    """
    global _searched_locations
    _searched_locations = []

    # Step 1: Read TESSERACT_PATH from settings / env
    logger.info("Reading TESSERACT_PATH...")
    path = settings.TESSERACT_PATH or os.getenv("TESSERACT_PATH")
    if path:
        _searched_locations.append(f"Environment/Settings (TESSERACT_PATH): {path}")
        if os.path.isfile(path):
            return path
        else:
            logger.warning(f"Configured TESSERACT_PATH does not exist: {path}")
    else:
        _searched_locations.append("Environment/Settings (TESSERACT_PATH): (not configured)")

    # Step 2: Search PATH
    logger.info("Searching PATH...")
    detected_path = shutil.which("tesseract")
    if detected_path:
        _searched_locations.append(f"System PATH (shutil.which): {detected_path}")
        if os.path.isfile(detected_path):
            return detected_path
    else:
        _searched_locations.append("System PATH (shutil.which): (not found on system PATH)")

    # Step 3: Search common installation paths
    logger.info("Searching common installation paths...")
    common_paths = [
        # Linux
        "/usr/bin/tesseract",
        "/usr/local/bin/tesseract",
        # Windows
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        # macOS
        "/opt/homebrew/bin/tesseract",
        "/usr/local/bin/tesseract",
    ]
    for p in common_paths:
        _searched_locations.append(f"Common Path Check: {p}")
        if os.path.exists(p) and os.path.isfile(p):
            return p

    return None

def get_expected_tesseract_path() -> str:
    """Returns platform-specific default path for warning logs."""
    path = settings.TESSERACT_PATH or os.getenv("TESSERACT_PATH")
    if path:
        return path
    
    system = platform.system().lower()
    if "windows" in system:
        return r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    elif "darwin" in system:
        if os.path.exists("/opt/homebrew/bin/tesseract"):
            return "/opt/homebrew/bin/tesseract"
        return "/usr/local/bin/tesseract"
    else:
        return "/usr/bin/tesseract"

def configure_and_verify_tesseract() -> tuple[bool, Optional[str], Optional[str]]:
    """
    Configures pytesseract.pytesseract.tesseract_cmd and retrieves version.
    Returns:
        tuple: (is_detected: bool, path: Optional[str], version: Optional[str])
    """
    global _tesseract_available, _tesseract_resolved_path, _tesseract_version

    ensure_tesseract_path_in_env()

    path = get_tesseract_path()
    _tesseract_resolved_path = path

    if not path:
        logger.warning("Tesseract not installed.")
        _tesseract_available = False
        _tesseract_version = None
        return False, None, None

    pytesseract.pytesseract.tesseract_cmd = path
    logger.info(f"Found executable at: {path}")

    try:
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Path is not a file: {path}")
        version = pytesseract.get_tesseract_version()
        _tesseract_version = str(version).strip()
        _tesseract_available = True
        logger.info(f"Version {_tesseract_version}")
        return True, path, _tesseract_version
    except Exception as e:
        logger.warning(f"Error checking Tesseract version at {path}: {e}")
        _tesseract_available = False
        _tesseract_version = None
        return False, path, None

def verify_ocr_installation() -> Dict[str, Any]:
    """Generates diagnostics for the Tesseract OCR installation."""
    logger.info("Running diagnostics: verify_ocr_installation()...")
    path = get_tesseract_path()
    if not path:
        logger.warning("Diagnostics: Tesseract not found on system.")
        return {
            "installed": False,
            "reason": "Executable not found"
        }
    
    if not os.path.isfile(path):
        logger.warning(f"Diagnostics: Resolved path is not a file: {path}")
        return {
            "installed": False,
            "reason": f"Path is not a file: {path}"
        }

    orig_cmd = pytesseract.pytesseract.tesseract_cmd
    pytesseract.pytesseract.tesseract_cmd = path
    try:
        version = pytesseract.get_tesseract_version()
        version_str = str(version).strip()
        logger.info(f"Diagnostics: Tesseract is verified at {path} (version {version_str})")
        return {
            "installed": True,
            "version": version_str,
            "path": path
        }
    except Exception as e:
        logger.warning(f"Diagnostics: Failed to get Tesseract version at {path}: {e}")
        return {
            "installed": False,
            "reason": f"Failed to run Tesseract version command: {e}"
        }
    finally:
        pytesseract.pytesseract.tesseract_cmd = orig_cmd

# Run verification on import
configure_and_verify_tesseract()

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}
SUPPORTED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | {".pdf"}


class OCRExtractor:
    """
    Tesseract-backed OCR extraction service supporting Images (PNG, JPG, JPEG, TIFF) and PDF documents.
    """

    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            global _tesseract_available, _tesseract_resolved_path, _tesseract_version
            try:
                version = pytesseract.get_tesseract_version()
                _tesseract_version = str(version).strip()
                _tesseract_resolved_path = tesseract_cmd
                _tesseract_available = True
            except Exception as e:
                logger.warning(f"Error checking Tesseract version for custom path {tesseract_cmd}: {e}")
                _tesseract_available = False

    def extract_from_image(self, image: Image.Image) -> str:
        """
        Preprocesses a single PIL Image and runs Tesseract OCR.

        Args:
            image: PIL Image object.

        Returns:
            str: Extracted text string.
        """
        if not _tesseract_available:
            raise OCRAvailabilityException(
                reason="Tesseract executable not found",
                solution="Install Tesseract OCR or configure TESSERACT_PATH",
                searched_locations=_searched_locations,
                status_code=500
            )

        try:
            preprocessed_img = preprocess_image(image)
            text = pytesseract.image_to_string(preprocessed_img)
            return text.strip()
        except pytesseract.TesseractNotFoundError:
            raise OCRAvailabilityException(
                reason="Tesseract executable not found",
                solution="Install Tesseract OCR or configure TESSERACT_PATH",
                searched_locations=_searched_locations,
                status_code=500
            )
        except Exception as e:
            logger.error(f"Image OCR execution error: {e}")
            raise HTTPException(status_code=400, detail=f"Unreadable or corrupted image: {str(e)}")

    def extract_from_pdf_bytes(self, pdf_bytes: bytes) -> tuple[str, int]:
        """
        Converts PDF pages into images and extracts OCR text page-by-page.

        Args:
            pdf_bytes: Raw bytes of the PDF file.

        Returns:
            tuple[str, int]: Tuple of (merged_text, page_count).
        """
        pages_images: List[Image.Image] = []

        # Attempt pdf2image conversion first
        if HAS_PDF2IMAGE:
            try:
                pages_images = convert_from_bytes(pdf_bytes, dpi=200)
            except Exception as pdf_err:
                logger.warning(f"pdf2image conversion failed ({pdf_err}). Attempting PyMuPDF rendering fallback...")
                pages_images = []

        # Fallback to PyMuPDF (fitz) if pdf2image fails or is unavailable
        if not pages_images and HAS_PYMUPDF:
            try:
                doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                for page in doc:
                    pix = page.get_pixmap(dpi=200)
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    pages_images.append(img)
                doc.close()
            except Exception as fitz_err:
                logger.error(f"PyMuPDF rendering fallback failed: {fitz_err}")

        if not pages_images:
            raise HTTPException(
                status_code=400,
                detail="Corrupted PDF file or unable to render PDF pages into images."
            )

        extracted_pages_text = []
        for idx, page_img in enumerate(pages_images):
            page_text = self.extract_from_image(page_img)
            if page_text:
                extracted_pages_text.append(f"--- Page {idx + 1} ---\n{page_text}")

        merged_text = "\n\n".join(extracted_pages_text)
        return merged_text, len(pages_images)

    def process(
        self,
        file_input: Union[str, bytes, BinaryIO, UploadFile],
        filename: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extracts text from an image or PDF file input.

        Args:
            file_input: File path string, raw bytes, or file-like object.
            filename: Optional filename to inspect extension.

        Returns:
            Dict[str, Any]: Dictionary containing 'text', 'pages', and 'source_type'.
        """
        start_time = time.time()
        source_name = filename or ""

        if isinstance(file_input, UploadFile):
            source_name = source_name or file_input.filename or ""
            file_bytes = file_input.file.read()
        elif isinstance(file_input, str):
            source_name = source_name or file_input
            if not os.path.exists(file_input):
                raise HTTPException(status_code=400, detail=f"File not found at path: {file_input}")
            with open(file_input, "rb") as f:
                file_bytes = f.read()
        elif isinstance(file_input, bytes):
            file_bytes = file_input
        elif hasattr(file_input, "read"):
            file_bytes = file_input.read()
        else:
            raise HTTPException(status_code=400, detail="Invalid file input type.")

        if not file_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        ext = os.path.splitext(source_name)[1].lower() if source_name else ""

        # Determine if PDF
        is_pdf = ext == ".pdf" or file_bytes.startswith(b"%PDF-")

        logger.info(f"OCR started: file='{source_name}', type={'PDF' if is_pdf else 'Image'}, size={len(file_bytes)} bytes")

        if is_pdf:
            extracted_text, page_count = self.extract_from_pdf_bytes(file_bytes)
            source_type = "pdf"
        else:
            # Handle Image input
            try:
                img = Image.open(io.BytesIO(file_bytes))
            except Exception as img_err:
                logger.error(f"Failed to open image file: {img_err}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported or corrupted image file format ({ext or 'unknown'})."
                )

            extracted_text = self.extract_from_image(img)
            page_count = 1
            source_type = ext.lstrip(".") if ext else "image"

        elapsed_time = time.time() - start_time
        logger.info(
            f"OCR finished: pages={page_count}, source_type='{source_type}', "
            f"chars_extracted={len(extracted_text)}, time_taken={elapsed_time:.2f}s"
        )

        if not extracted_text or not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="OCR engine completed but failed to extract any readable text from the document."
            )

        return {
            "text": extracted_text,
            "pages": page_count,
            "source_type": source_type
        }


def extract_text(
    file_input: Union[str, bytes, BinaryIO, UploadFile],
    filename: Optional[str] = None
) -> Dict[str, Any]:
    """
    Functional entry point for extracting text from an image or PDF using Tesseract OCR.

    Args:
        file_input: File path, bytes, or file-like UploadFile object.
        filename: Optional filename for extension detection.

    Returns:
        Dict[str, Any]: Dictionary containing 'text', 'pages', and 'source_type'.
    """
    extractor = OCRExtractor()
    return extractor.process(file_input=file_input, filename=filename)
