import sys
import os
from PIL import Image
import io
import json
from fastapi.testclient import TestClient

# Add backend folder to python path (needed for direct runner execution)
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app

def test_upload_flow():
    client = TestClient(app)
    from app.services.ocr.extract import configure_and_verify_tesseract, verify_ocr_installation
    configure_and_verify_tesseract()
    diagnostics = verify_ocr_installation()
    
    # Create a dummy image
    img = Image.new("RGB", (100, 100), color="white")
    img_bytes = io.BytesIO()
    img.save(img_bytes, format="PNG")
    img_bytes.seek(0)
    
    response = client.post(
        "/api/v1/upload/",
        files={"file": ("test.png", img_bytes, "image/png")}
    )
    
    if not diagnostics["installed"]:
        # Assertions for structured error response when Tesseract is missing
        data = response.json()
        assert response.status_code == 500
        assert data["error"] == "OCR unavailable"
        assert "reason" in data
        assert "solution" in data
        
        from app.core.config import settings
        if settings.ENVIRONMENT == "development" or settings.LOG_LEVEL == "DEBUG":
            assert "debug_info" in data
            assert "searched_locations" in data["debug_info"]
            assert len(data["debug_info"]["searched_locations"]) > 0
    else:
        # If installed, processing a blank image should return 422
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data
        assert "failed to extract" in data["detail"].lower()

def test_verify_ocr_installation_diagnostics():
    from app.services.ocr.extract import verify_ocr_installation
    res = verify_ocr_installation()
    assert isinstance(res, dict)
    assert "installed" in res
    if res["installed"]:
        assert "version" in res
        assert "path" in res
    else:
        assert "reason" in res
