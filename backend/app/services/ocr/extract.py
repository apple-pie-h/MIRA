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


def _configure_tesseract_cmd() -> None:
    """Configures the Tesseract executable path if provided via environment or settings."""
    tesseract_path = settings.TESSERACT_PATH or os.getenv("TESSERACT_PATH")
    if tesseract_path:
        pytesseract.pytesseract.tesseract_cmd = tesseract_path
        logger.debug(f"Configured custom Tesseract binary path: {tesseract_path}")


_configure_tesseract_cmd()

SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}
SUPPORTED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | {".pdf"}


class OCRExtractor:
    """
    Tesseract-backed OCR extraction service supporting Images (PNG, JPG, JPEG, TIFF) and PDF documents.
    """

    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extract_from_image(self, image: Image.Image) -> str:
        """
        Preprocesses a single PIL Image and runs Tesseract OCR.

        Args:
            image: PIL Image object.

        Returns:
            str: Extracted text string.
        """
        try:
            preprocessed_img = preprocess_image(image)
            text = pytesseract.image_to_string(preprocessed_img)
            return text.strip()
        except pytesseract.TesseractNotFoundError:
            raise HTTPException(
                status_code=500,
                detail="Tesseract OCR executable was not found. Please install Tesseract-OCR or set TESSERACT_PATH."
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
