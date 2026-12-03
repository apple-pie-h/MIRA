# MIRA — Making Information Readable & Accessible

MIRA is an AI-powered legal information assistant for citizens of Nepal. It uses Retrieval-Augmented Generation (RAG) grounded in Nepal's **Lands Act, 2021 (1964)**, Tesseract OCR for scanned document simplification and constitutional mapping, a client-side document form wizard, and a demonstration legal advisor directory.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Problem Statement](#problem-statement)
3. [Features](#features)
4. [Technology Stack](#technology-stack)
5. [Architecture Overview](#architecture-overview)
6. [Project Folder Structure](#project-folder-structure)
7. [Prerequisites](#prerequisites)
8. [Local Development Setup](#local-development-setup)
9. [Environment Variable Configuration](#environment-variable-configuration)
10. [Qdrant Cloud Setup](#qdrant-cloud-setup)
11. [Groq API Configuration](#groq-api-configuration)
12. [Render Deployment (Backend)](#render-deployment-backend)
13. [Vercel Deployment (Frontend)](#vercel-deployment-frontend)
14. [CORS Configuration](#cors-configuration)
15. [API Endpoints](#api-endpoints)
16. [Running Tests](#running-tests)
17. [Troubleshooting](#troubleshooting)
18. [Demo Legal Advisor Disclaimer](#demo-legal-advisor-disclaimer)
19. [Known Limitations](#known-limitations)

---

## Project Overview

MIRA bridges the gap between dense Nepalese statutory language and everyday citizens. Users can:

- Ask land-law questions in English or Nepali through both the **main Legal Chatbot** and the **bottom-right Floating AI Assistant**, powered by a single unified FastAPI + Qdrant Cloud + Groq RAG pipeline.
- Upload scanned PDFs or images of civic/legal documents to extract text via **Tesseract OCR**, evaluate document completeness, simplify clauses, and highlight relevant Articles of the Constitution of Nepal.
- Generate printable draft civic forms (Property Purchase Information Form, Tax Clearance Request Form, Buyer Ceiling Declaration Form).
- Browse a filterable **Demo Legal Advisors** directory populated strictly with fictional demonstration profiles.

---

## Problem Statement

1. **Complex Legal Terminology:** Nepalese administrative notices and land statutes use specialized terms (*Moha*, *Kut*, *Lalpurja*, *Kitta*, *Hadbandi*) that are difficult for non-specialists to interpret.
2. **Hallucination Risk in Generic LLMs:** General-purpose AI models often fabricate statutory sections when asked about Nepali land law without grounded document retrieval.
3. **Inaccessible Document Review:** Citizens often struggle to verify whether scanned land documents contain essential details or understand what procedural steps to follow at local Malpot / Ward offices.

---

## Features

- **Unified Grounded RAG Pipeline (`/api/v1/chat/` & `/api/v1/ask`):** Both the main Legal Chatbot, the floating bottom-right chatbot, and direct API callers share one canonical pipeline (`RAGService.run_rag_pipeline`) with `BAAI/bge-small-en-v1.5` embeddings, Qdrant Cloud retrieval, conversation history support, language selection (`en` / `ne`), and section citations.
- **Floating AI Chatbot:** Responsive bottom-right chat widget accessible across the application with conversation context, loading states, duplicate-submit protection, readable error display, and inline citations.
- **OCR Document Analyzer (`/api/v1/upload/`):** Extracts text from PDFs/images via Tesseract OCR (`pytesseract`, `pdf2image` / `pymupdf`), audits key document fields, and summarizes provisions using Groq.
- **Bilingual UI (English / नेपाली):** Toggle interface text and AI response language without polluting vector search queries.
- **Document Form Wizard:** Client-side multi-step wizard for generating print-ready draft forms.
- **Demo Legal Advisors Directory (`/api/v1/advisor/`):** Filterable by district, language, specialization, and consultation mode using clearly labeled fictional demo profiles.

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| **Frontend** | React 19, Vite 8, Tailwind CSS v4, Framer Motion, Axios, Lucide React |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 / pydantic-settings, HTTPX |
| **Vector Database** | Qdrant Cloud (`qdrant-client`, 384-dim Cosine vectors, `land_act` collection) |
| **Embeddings** | Sentence Transformers (`BAAI/bge-small-en-v1.5`, 384 dimensions) |
| **LLM Provider** | Groq REST API (`llama-3.3-70b-versatile`) |
| **OCR & PDF** | Tesseract OCR (`pytesseract`), Pillow, `pdf2image`, PyMuPDF (`pymupdf`) |
| **Hosting** | Vercel (Frontend), Render (Backend) |

---

## Architecture Overview

```mermaid
flowchart LR
    User["User Browser (Desktop / Mobile)"] --> Vercel["Vercel (React + Vite SPA)"]
    Vercel -->|"HTTPS JSON (VITE_API_BASE_URL + CORS)"| Render["Render (FastAPI + Uvicorn)"]
    Render -->|"Encode Query (BAAI/bge-small-en-v1.5, 384d)"| Emb["SentenceTransformer Model"]
    Render -->|"Vector Search (QDRANT_URL + QDRANT_API_KEY)"| Qdrant["Qdrant Cloud (Collection: land_act)"]
    Render -->|"System Prompt + History + Retrieved Sections"| Groq["Groq API (llama-3.3-70b-versatile)"]
    Render -->|"Tesseract + PyMuPDF"| OCR["OCR Document Processor"]
    Groq --> Render
    Qdrant --> Render
    Render -->|"Answer + Section Citations"| Vercel
```

---

## Project Folder Structure

```text
MIRA/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── advisor.py
│   │   │   │   ├── advisor_marketplace.py
│   │   │   │   ├── ask.py
│   │   │   │   ├── chat.py
│   │   │   │   ├── legal.py
│   │   │   │   ├── upload.py
│   │   │   │   └── voice.py
│   │   │   ├── dependencies.py
│   │   │   ├── exceptions.py
│   │   │   ├── middleware.py
│   │   │   └── router.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── constants.py
│   │   │   ├── logging.py
│   │   │   └── prompts.py
│   │   ├── database/
│   │   │   ├── models.py
│   │   │   ├── postgres.py
│   │   │   └── qdrant.py
│   │   ├── schemas/
│   │   │   ├── advisor.py
│   │   │   ├── advisor_marketplace.py
│   │   │   ├── chat.py
│   │   │   ├── legal.py
│   │   │   └── upload.py
│   │   ├── services/
│   │   │   ├── ocr/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── extract.py
│   │   │   │   └── preprocess.py
│   │   │   ├── advisor_marketplace_service.py
│   │   │   ├── advisor_service.py
│   │   │   ├── citation_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── legal_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── ocr_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── roadmap_service.py
│   │   │   └── speech_service.py
│   │   ├── utils/
│   │   │   ├── file_handler.py
│   │   │   ├── helpers.py
│   │   │   ├── parser.py
│   │   │   └── validators.py
│   │   └── main.py
│   ├── knowledge_base/
│   │   ├── processed/
│   │   │   ├── detected_sections.json
│   │   │   ├── embeddings.pkl
│   │   │   ├── land_act.json
│   │   │   ├── metadata.json
│   │   │   └── raw_pages.json
│   │   ├── raw/
│   │   │   └── LandAct.pdf
│   │   └── scripts/
│   │       ├── build_json.py
│   │       ├── create_embeddings.py
│   │       ├── detect_sections.py
│   │       ├── extract_pdf.py
│   │       └── upload_qdrant.py
│   ├── tests/
│   │   ├── test_advisor_marketplace.py
│   │   ├── test_ask.py
│   │   ├── test_chat_audit.py
│   │   ├── test_rag_consistency.py
│   │   └── test_tesseract.py
│   ├── .env.example
│   ├── README.md
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Advisor/AdvisorGrid.jsx
│   │   │   ├── Chat/ChatInterface.jsx
│   │   │   ├── Chat/ChatMessageContent.jsx
│   │   │   ├── Chat/FloatingChatbot.jsx
│   │   │   ├── Common/Logo.jsx
│   │   │   ├── Common/SummaryBox.jsx
│   │   │   ├── Dashboard/RecentDocuments.jsx
│   │   │   ├── Documents/DocumentServices.jsx
│   │   │   ├── Laws/RelevantLaws.jsx
│   │   │   ├── Layout/Sidebar.jsx
│   │   │   ├── OCR/DocumentScore.jsx
│   │   │   ├── OCR/OcrResult.jsx
│   │   │   ├── Plans/PricingPlans.jsx
│   │   │   └── Upload/UploadBox.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   └── Landing.jsx
│   │   ├── services/api.js
│   │   ├── utils/translations.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── vercel.json
│   └── vite.config.js
├── render.yaml
└── README.md
```

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- **Qdrant Cloud** cluster (`QDRANT_URL` and `QDRANT_API_KEY`)
- **Groq API Key** (`GROQ_API_KEY`)
- **Tesseract OCR** (required for document OCR uploads; see `backend/README.md` for OS-specific installation)

---

## Local Development Setup

### 1. Backend Installation and Startup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # Edit .env with your Qdrant Cloud & Groq keys
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

OpenAPI docs will be available at `http://localhost:8000/docs`.

### 2. Frontend Installation and Startup

```bash
cd frontend
npm install
cp .env.example .env.local  # Defaults to http://localhost:8000 in dev
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Environment Variable Configuration

### Backend (`backend/.env` / Render)

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `ENVIRONMENT` | Yes (prod) | `development` | Set to `production` on Render |
| `QDRANT_URL` | Yes | — | Qdrant Cloud cluster URL |
| `QDRANT_API_KEY` | Yes | — | Qdrant Cloud API key |
| `QDRANT_COLLECTION` | Yes | `land_act` | Qdrant collection name (384-dim Cosine) |
| `LLM_PROVIDER` | Yes | `groq` | LLM provider identifier |
| `GROQ_API_KEY` | Yes | — | Groq API key |
| `GROQ_MODEL` | No | `llama-3.3-70b-versatile` | Groq chat completion model |
| `EMBEDDING_MODEL_NAME` | No | `BAAI/bge-small-en-v1.5` | Must match Qdrant vector dimensions (384) |
| `CORS_ORIGINS` | Yes (prod) | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed origins (no `*` in prod) |
| `CORS_ORIGIN_REGEX` | No | — | Optional regex for Vercel preview URLs (e.g. `https://.*\.vercel\.app`) |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `DEBUG` | No | `false` | Adds timing/prompt metrics to `/api/v1/ask` |
| `TESSERACT_PATH` | No | Auto-detected | Optional explicit path to `tesseract` binary |

### Frontend (`frontend/.env.local` / Vercel)

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `VITE_API_BASE_URL` | Yes (prod) | `http://localhost:8000` (dev only) | Render backend base URL (e.g. `https://mira-backend.onrender.com`) |

---

## Qdrant Cloud Setup

1. Create a cluster in **Qdrant Cloud** and note your cluster URL and API key.
2. Verify your collection (`land_act`) uses **384-dimensional Cosine vectors** matching `BAAI/bge-small-en-v1.5`.
3. If your Qdrant Cloud collection is empty and needs to be seeded from the precomputed embeddings in `backend/knowledge_base/processed/embeddings.pkl`, run:

```bash
cd backend
python knowledge_base/scripts/upload_qdrant.py
```

Pass `--recreate` only if you intentionally want to rebuild an incompatible collection. Do not recreate an existing production collection unnecessarily.

---

## Groq API Configuration

1. Generate an API key at [Groq Console](https://console.groq.com/keys).
2. Set `GROQ_API_KEY` and `GROQ_MODEL=llama-3.3-70b-versatile` in `backend/.env` (locally) or Render environment variables (production).
3. Verify connectivity via `GET /health/llm` or `GET /health`.

---

## Render Deployment (Backend)

A blueprint is included at [`render.yaml`](render.yaml), or configure a Web Service manually in Render:

- **Root Directory:** `backend`
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Environment Variables:** Add `ENVIRONMENT=production`, `QDRANT_URL`, `QDRANT_API_KEY`, `QDRANT_COLLECTION=land_act`, `LLM_PROVIDER=groq`, `GROQ_API_KEY`, `GROQ_MODEL=llama-3.3-70b-versatile`, `EMBEDDING_MODEL_NAME=BAAI/bge-small-en-v1.5`, `CORS_ORIGINS=https://your-vercel-domain.vercel.app`, and optionally `CORS_ORIGIN_REGEX=https://.*\.vercel\.app`.

---

## Vercel Deployment (Frontend)

1. Import the repository into Vercel and set **Root Directory** to `frontend`.
2. **Framework Preset:** Vite (`npm run build`, output directory `dist`).
3. [`frontend/vercel.json`](frontend/vercel.json) handles SPA fallback routing to `index.html`.
4. Add environment variable:
   - `VITE_API_BASE_URL=https://your-render-backend.onrender.com`
5. Deploy and verify `CORS_ORIGINS` on Render includes the deployed Vercel URL.

---

## CORS Configuration

FastAPI CORS in `backend/app/main.py` enforces explicit origins (`allow_credentials=False`, `allow_origins` parsed from `CORS_ORIGINS`, plus optional `CORS_ORIGIN_REGEX`). Wildcard `*` is never combined with credentials, and preflight `OPTIONS` requests are explicitly enabled.

---

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | Root service status |
| `GET` | `/health` | Combined API, Qdrant Cloud, and Groq configuration health check |
| `GET` | `/health/llm` | Live Groq completion connectivity check |
| `POST` | `/api/v1/chat/` | Unified RAG legal assistant endpoint (supports `history`, `top_k`, `legal_category`, `language`) |
| `POST` | `/api/v1/ask` | Unified RAG legal Q&A endpoint sharing the same pipeline as `/api/v1/chat/` |
| `POST` | `/api/v1/upload/` | Upload PDF/image for Tesseract OCR, document integrity score, and Groq summary |
| `GET` | `/api/v1/legal/sections` | List/filter Lands Act sections |
| `GET` | `/api/v1/legal/sections/{section_number}` | Retrieve a specific section |
| `GET` | `/api/v1/legal/categories` | List legal categories |
| `GET` | `/api/v1/legal/search` | Keyword search over `land_act.json` |
| `POST` | `/api/v1/legal/citations/verify` | Verify section citations |
| `GET` | `/api/v1/advisor/` | List/filter fictional demonstration advisor profiles |
| `POST` | `/api/v1/advisor/rights-and-duties` | Role-based rights & responsibilities summary |
| `POST` | `/api/v1/advisor/procedure-roadmap` | Procedure steps and document checklist |
| `POST` | `/api/v1/voice/query` | Voice-friendly concise RAG response |

---

## Running Tests

### Backend Tests

```bash
cd backend
python -m pytest -v
```

*(If `pytest` is not installed in your environment, test functions can be executed directly with Python or after `pip install pytest`.)*

### Frontend Production Build

```bash
cd frontend
npm run build
```

---

## Troubleshooting

- **CORS error in browser:** Verify `CORS_ORIGINS` on Render matches your exact Vercel URL (`https://...`, no trailing slash). Use `CORS_ORIGIN_REGEX=https://.*\.vercel\.app` for preview deployments.
- **Qdrant 503 error in production:** Confirm `QDRANT_URL`, `QDRANT_API_KEY`, and `QDRANT_COLLECTION` are set in Render and that the `land_act` collection exists with 384-dim Cosine vectors.
- **Groq errors / rate limits:** Check `GROQ_API_KEY` and `/health/llm`.
- **OCR unavailable on Linux/Render:** Ensure the `tesseract-ocr` system package is installed in the container/OS if OCR uploads are required in production.
- **Slow first request on Render:** Render free/starter instances spin down when idle, and `BAAI/bge-small-en-v1.5` loads on first embedding call.

---

## Demo Legal Advisor Disclaimer

> **Demo Profiles – These profiles are fictional and provided for demonstration purposes only. They do not represent real or verified legal professionals.**

MIRA provides educational legal information and procedural guidance only. It does not replace licensed advocates, courts, or official government authorities.

---

## Known Limitations

- The RAG knowledge base currently indexes Nepal's **Lands Act, 2021 (1964)** (56 sections in `land_act.json` / `land_act` collection).
- Chat conversation history is stored in client session state (not persisted in PostgreSQL).
- PostgreSQL persistence (`query_logs` / `document_uploads`) is optional and skipped if no database instance is configured.
- Tesseract OCR on hosted Render Python native runtimes requires `tesseract-ocr` to be available in the runtime environment (or a Docker image with Tesseract installed).
- Live Render, Vercel, Qdrant Cloud, and Groq production integration requires valid live credentials and deployed services.
