"""
OCR Service package for BhumiSetu document processing.
"""

from app.services.ocr.extract import extract_text, OCRExtractor
from app.services.ocr.preprocess import preprocess_image

__all__ = ["extract_text", "OCRExtractor", "preprocess_image"]
