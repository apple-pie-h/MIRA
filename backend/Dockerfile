FROM python:3.10-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgomp1 \
        poppler-utils \
        tesseract-ocr \
        tesseract-ocr-eng \
        tesseract-ocr-nep \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir \
    --index-url https://download.pytorch.org/whl/cpu \
    --extra-index-url https://pypi.org/simple \
    "torch==2.14.1+cpu"
RUN pip install --no-cache-dir -r requirements.txt -c constraints.txt \
    && pip check \
    && python -c "import torch; assert torch.version.cuda is None; assert not torch.cuda.is_available(); print(f'CPU-only PyTorch {torch.__version__} verified')"

COPY . .

ENV OCR_LANGUAGES=eng+nep

EXPOSE 10000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
