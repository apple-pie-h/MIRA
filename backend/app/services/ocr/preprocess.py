"""
Lightweight Image Preprocessing Module for Tesseract OCR.
"""

from PIL import Image, ImageFilter, ImageOps
from app.core.logging import logger


def preprocess_image(image: Image.Image) -> Image.Image:
    """
    Applies lightweight preprocessing to improve Tesseract OCR extraction quality.

    Pipeline:
    1. Convert to grayscale ('L')
    2. Upscale image if minimum dimension is below threshold (< 1000px)
    3. Apply lightweight median filter to reduce background noise
    4. Apply binary thresholding for enhanced textual contrast

    Args:
        image: Source PIL Image object.

    Returns:
        Image.Image: Cleaned preprocessed PIL Image object ready for OCR.
    """
    logger.debug("Starting image preprocessing for Tesseract OCR...")

    # 1. Convert image to grayscale
    if image.mode != "L":
        grayscale = ImageOps.grayscale(image)
    else:
        grayscale = image.copy()

    # 2. Resize image if dimensions are too small for accurate OCR
    width, height = grayscale.size
    min_dimension = 1000
    if width < min_dimension or height < min_dimension:
        scale = max(min_dimension / width, min_dimension / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        grayscale = grayscale.resize((new_width, new_height), Image.Resampling.LANCZOS)
        logger.debug(f"Resized image from ({width}x{height}) to ({new_width}x{new_height})")

    # 3. Apply light median filter to remove speckle noise
    denoised = grayscale.filter(ImageFilter.MedianFilter(size=3))

    # 4. Apply binary thresholding (converting light pixels to 255, dark to 0)
    threshold_cutoff = 180
    binary = denoised.point(lambda p: 255 if p > threshold_cutoff else 0, mode="1")

    # Convert back to mode 'L' for pytesseract compatibility
    cleaned_image = binary.convert("L")
    return cleaned_image
