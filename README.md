# MIRA: Making Information Readable & Accessible

An AI-powered civic legal assistant for citizens of Nepal. MIRA reads administrative documents, contracts, and legal notices using Tesseract OCR, detects their language, maps citations to matching fundamental rights in the Constitution of Nepal, and provides interactive Q&A guidance grounded strictly in Nepal's land laws using a Retrieval-Augmented Generation (RAG) pipeline.

---

## Directory Structure

```text
CodeFest-Hackathon/
├── backend/                   # FastAPI Python API
│   ├── app/                   # Core application endpoints, logic, database, & services
│   ├── knowledge_base/        # RAG legislation storage (raw PDFs and processed JSONs)
│   ├── tests/                 # Unit and integration test suites
│   ├── .env.example           # Developer environment templates
│   └── requirements.txt       # Python backend dependencies
│
├── frontend/                  # React Vite Frontend (Tailwind CSS v4, Framer Motion)
│   ├── src/                   # React components, pages, hooks, and services
│   ├── public/                # Static brand assets
│   ├── package.json           # Frontend dependency specs
│   └── vite.config.js         # Build orchestration configs
│
└── README.md                  # Main root developer guide
```

---

## Quickstart Guide

### 1. Prerequisite Systems
- **Python 3.10+** (tested up to 3.14)
- **NodeJS 18+**
- **Tesseract OCR** (installed locally and available in system environment PATH)
- **PostgreSQL Database** (optional, mocks are loaded by default if connection falls back)

---

### 2. Backend Setup
1. Move to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Create and activate a python virtual environment:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```
3. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the environment template and configure local keys:
   ```bash
   copy .env.example .env
   ```
   *Note: Edit `.env` to insert your `GROQ_API_KEY` for LLM support.*
5. Run the uvicorn development server:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
   The API documentation will be available at `http://localhost:8000/docs`.

---

### 3. Frontend Setup
1. Move to the `frontend/` directory:
   ```bash
   cd ../frontend
   ```
2. Install NodeJS dependencies:
   ```bash
   npm install
   ```
3. Launch the local dev server:
   ```bash
   npm run dev
   ```
   The app will run locally at `http://localhost:5173`.

---

## Running Verification Tests

To verify that the application modules, chatbots, and APIs behave correctly, navigate to the `backend/` directory and run the test suites:

```bash
cd backend
python -m unittest discover -s tests
```

---

## Security Guidelines
- **No Hardcoded Secrets**: Ensure all environment variables (e.g. API keys, database urls) are stored inside local `.env` profiles, which are excluded from Git repository history by `.gitignore`.
- **CORS Restricted Origins**: Adjust the `CORS_ORIGINS` setting inside the backend environment to match allowed deployment domains when promoting the application to production.
