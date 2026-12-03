# MIRA Backend - Tesseract OCR Configuration

This repository contains the backend services for MIRA. It uses Tesseract OCR to extract text from images and PDF files during document uploads.

## Tesseract OCR Installation

To use OCR functionality, you must install Tesseract OCR on your system. Follow the platform-specific instructions below:

### Ubuntu / Debian
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-nep poppler-utils
```

### Fedora
```bash
sudo dnf install tesseract
```

### Arch Linux
```bash
sudo pacman -S tesseract
```

### macOS
```bash
brew install tesseract
```

### Windows
1. Download the official Tesseract installer from [UB Mannheim's Tesseract page](https://github.com/UB-Mannheim/tesseract/wiki).
2. Run the installer and note the installation directory (usually `C:\Program Files\Tesseract-OCR`).
3. Add the installation folder path to your user/system environment variables `Path`, or configure the `TESSERACT_PATH` variable in your `.env` file (see Configuration below).

---

## Verification

After installing, verify that Tesseract is accessible on your path by running:
```bash
tesseract --version
```

---

## Configuration

If Tesseract is installed at a non-standard location or is not on your system `PATH`, you can configure the exact path to the executable in the `.env` file located in the root of the backend folder.

Edit your `.env` file and set `TESSERACT_PATH`:

```env
# OCR Configuration
TESSERACT_PATH="/usr/bin/tesseract"

# Windows example:
# TESSERACT_PATH="C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
```

If `TESSERACT_PATH` is left empty or commented out, MIRA will automatically attempt to locate the `tesseract` executable on the system path using Python's auto-detection.

Set `OCR_LANGUAGES=eng+nep` to recognize English and Nepali, and install the matching Tesseract trained-data packages. The Render Docker image installs both language packages and Poppler; configure `OCR_LANGUAGES=eng+nep` in Render.

---

## Startup Log Messages

On starting the FastAPI application, the startup log will output the following:

- **If detected:**
  ```
  ✓ Tesseract detected
  Version: x.x.x
  Executable: /usr/bin/tesseract
  ```
- **If missing:**
  ```
  ✗ Tesseract not found
  OCR disabled
  ```
  And a clear warning is printed to the log:
  ```
  WARNING: Tesseract executable not found.
  Expected path: /usr/bin/tesseract
  OCR endpoints will be unavailable.
  ```
