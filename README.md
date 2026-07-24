# MIRA: Making Information Readable & Accessible

An AI-powered civic legal assistant for citizens of Nepal. MIRA reads administrative documents, municipal notices, and contracts using Tesseract OCR, maps context to matching protections under the Constitution of Nepal, and provides Q&A guidance grounded strictly in Nepal's land laws using a Retrieval-Augmented Generation (RAG) pipeline.

---

## 📖 Table of Contents
1. [Problem Statement](#-problem-statement)
2. [Solution](#-solution)
3. [Key Features](#-key-features)
4. [How the System Works](#-how-the-system-works)
5. [Tech Stack](#-tech-stack)
6. [Project Architecture & Folder Structure](#-project-architecture--folder-structure)
7. [Setup and Installation](#-setup-and-installation)
8. [How to Run the Project](#-how-to-run-the-project)
9. [API Endpoints](#-api-endpoints)
10. [Future Improvements](#-future-improvements)
11. [Team / Contributors](#-team--contributors)

---

## 🚨 Problem Statement
Navigating the legal landscape in Nepal presents severe hurdles for the general public due to:
* **Language & Jargon Barriers**: Municipal notices and administrative acts are filled with complex, Sanskritized-Nepali terminology (e.g., *Moha*, *Kut*, *Lalpurja*) which is difficult for average citizens to understand.
* **Lack of Accessible Guidance**: Identifying relevant fundamental protections under the Constitution of Nepal or resolving specific questions regarding the Lands Act, 2021 (1964) typically requires expensive consults.
* **Complicated Document Preparation**: Drafting standard civic documents (like Property Purchase Information Forms or Tax Clearance Requests) is manual and error-prone, leading to filing rejections at municipal registration desks.
* **LLM Hallucinations**: Standard public AI models hallucinate legal provisions without localized retrieval context, making them unreliable for legal education.

---

## 💡 Solution
**MIRA** acts as a localized legal companion to make legal information understandable and actionable for citizens:
* **OCR & Document Simplification**: Extracts text from uploaded files using Tesseract OCR and generates simplified summaries outlining key duties, dates, and actionable next steps.
* **Constitutional Rights Mapping**: Automatically correlates document contents with corresponding constitutional rights (e.g., Article 25 Right to Property, Article 18 Right to Equality).
* **Grounded RAG Chatbot**: An interactive chatbot grounded strictly in a pre-indexed vector database of Nepal's Lands Act, 2021, preventing hallucinated advice.
* **Interactive Document Services**: A step-by-step form wizard that generates standardized municipal forms ready for download in PDF format.
* **Advisor Marketplace**: A verified registry matching local citizens with advocates filtered by district, language, and consultation mode.

---

## 🌟 Key Features
* **Dynamic Language Switcher**: Localizes the entire user experience (landing layout, menus, dashboard counters, and chatbot prompts) between English and Nepali with a single click.
* **No-Hallucination Guardrails**: Detects unrelated queries (e.g., general conversation or queries outside Nepalese land laws) and directs the user back to supported topics.
* **Dynamic Citations List**: Chat references are displayed as small bubbles below the response bubble instead of cluttering the answer text.
* **Automated PDF Generator**: Fills and formats Property Purchase Information Forms, Tax Clearance Requests, and Buyer Declarations for immediate printing.
* **Developer Debugging Metrics**: Monitors token queries, processing latency, and vector search relevance scores.

---

## ⚙️ How the System Works

### 1. Document Upload & OCR Simplification Pipeline
1. The user uploads an administrative PDF/image.
2. The backend converts pages to PIL images via `pdf2image` and runs `pytesseract` to extract raw string data.
3. The extracted text is analyzed to detect its language and compile a summary, action items checklist, and constitutional associations.

### 2. Retrieval-Augmented Generation (RAG) Chat Pipeline
1. The user inputs a query (e.g., *"What is the land ceiling limit in Terai?"*).
2. The query is encoded into a vector representation using the `SentenceTransformers` model.
3. The backend queries a local `Qdrant` vector database to retrieve the top matching statutory sections from the Lands Act.
4. The retrieved legal context is formatted alongside the user query and sent to the `Groq Cloud API` running `llama-3.3-70b-versatile`.
5. If the Groq connection fails or is rate-limited (HTTP 429), the backend falls back to a clean, offline status message detailing the retrieved citation numbers.

### 3. Document Services Wizard
1. The user selects a document type (e.g., Property Purchase Form).
2. The user inputs information through an interactive step-by-step form wizard.
3. The frontend formats the data and generates a downloadable PDF file.

---

## 🛠️ Tech Stack

### Backend
* **FastAPI (0.110.0+)**: Asynchronous REST API framework.
* **Uvicorn (0.28.0+)**: ASGI server.
* **Pydantic v2 (2.6.0+)**: Data validation schemas and settings.
* **PyMuPDF (1.24.0+)**: PDF text extractor.
* **SentenceTransformers (2.5.0+)**: Local text embedding generation (`BAAI/bge-small-en-v1.5`).
* **Qdrant Client (1.8.0+)**: Interface for vector search collection.
* **SQLAlchemy (2.0.28+) & Asyncpg (0.29.0+)**: Persistence layer for PostgreSQL.
* **Pytesseract (0.3.10+), Pillow, & pdf2image**: Image conversion and OCR parsing.
* **Groq SDK (0.9.0+)**: Asynchronous LLM connection provider.

### Frontend
* **React 19 & Vite 8**: Fast modular build environment.
* **Tailwind CSS v4**: Fluid responsive styling system.
* **Framer Motion 12**: Smooth transition animations.
* **React Router DOM 7**: Core page routing.
* **Axios 1**: Client-side API requests.

---

## 🏗️ Project Architecture / Folder Structure
```text
CodeFest-Hackathon/
├── backend/                             # Python Backend API
│   ├── app/                             # Core Application Modules
│   │   ├── api/                         # Endpoint Controllers & Middleware
│   │   │   ├── routes/                  # Route Files (upload, chat, legal, voice, ask, advisor)
│   │   │   ├── dependencies.py          # Dependency Injection (database, RAG service)
│   │   │   ├── middleware.py            # Custom Timing Middleware
│   │   │   └── router.py                # Main Router Registry
│   │   │
│   │   ├── core/                        # System Configurations
│   │   │   ├── config.py                # Settings Validation (Pydantic-Settings)
│   │   │   ├── logging.py               # Transmitted Activity Logger
│   │   │   └── prompts.py               # System & RAG Prompt Templates
│   │   │
│   │   ├── database/                    # Database Setup
│   │   │   ├── models.py                # SQLAlchemy Models (query_logs, document_uploads)
│   │   │   └── postgres.py              # PostgreSQL Session Managers
│   │   │
│   │   ├── schemas/                     # Pydantic Schemas
│   │   │   ├── chat.py                  # Chat request/response schemas
│   │   │   └── document.py              # Document request/response schemas
│   │   │
│   │   └── services/                    # Business Logic Pipelines
│   │       ├── ocr_service.py           # Tesseract OCR Wrapper
│   │       ├── rag_service.py           # Qdrant Vector Search & RAG
│   │       ├── llm_service.py           # Groq LLM client & Fallback Synthesizer
│   │       ├── legal_service.py         # Statutory Clause Manager
│   │       ├── citation_service.py      # Constitutional Article Indexer
│   │       ├── speech_service.py        # Voice processing helper
│   │       └── advisor_service.py       # Advocate directory service
│   │
│   ├── knowledge_base/                  # Pre-Indexed Statutory Data
│   │   ├── processed/                   # Lands Act JSON file
│   │   └── raw/                         # Source Land Act PDF
│   │
│   ├── tests/                           # Unit and integration test suites
│   │   ├── test_chat_audit.py           # Chat fallback and response validations
│   │   ├── test_ask.py                  # Document QA validations
│   │   └── test_advisor_marketplace.py  # Advocate filtering tests
│   │
│   ├── .env.example                     # Environment Template
│   └── requirements.txt                 # Backend Python package list
│
├── frontend/                            # React Web Application
│   ├── src/                             # Core Source Directory
│   │   ├── components/                  # Reusable UI Components
│   │   │   ├── Advisor/                 # Advocate Grid
│   │   │   ├── Chat/                    # AI Chat Interface
│   │   │   ├── Common/                  # Layout Components (Sidebar, Logo, Loader)
│   │   │   ├── Documents/               # Document Form Wizards
│   │   │   ├── Laws/                    # Constitutional Article Badges
│   │   │   ├── OCR/                     # OCR Text Visualizers
│   │   │   ├── Plans/                   # MIRA Pricing Cards
│   │   │   └── Upload/                  # Drag-and-Drop Area
│   │   │
│   │   ├── pages/                       # SPA Pages
│   │   │   ├── Landing.jsx              # Static localized Homepage
│   │   │   └── Dashboard.jsx            # Main app panel layout
│   │   │
│   │   ├── services/                    # Axios API connections
│   │   ├── utils/                       # Language translation dictionaries
│   │   └── index.css                    # Global CSS Styles
│   │
│   ├── package.json                     # NodeJS package configurations
│   └── vite.config.js                   # Vite config
│
└── README.md                            # Main Developer Documentation
```

---

## 🛠️ Setup and Installation

### 1. Prerequisites
* **Python 3.10+** (tested up to 3.14)
* **NodeJS 18+**
* **Tesseract OCR**: Install on your system and verify it is added to your environment `PATH`.

### 2. Backend Setup
1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Set up a virtual environment and activate it:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the environment variables template and configure your parameters:
   ```bash
   copy .env.example .env
   ```
   *Note: Edit `.env` to specify your `GROQ_API_KEY` for LLM support.*

### 3. Frontend Setup
1. Navigate to the `frontend` folder:
   ```bash
   cd ../frontend
   ```
2. Install package dependencies:
   ```bash
   npm install
   ```

---

## 🚀 How to Run the Project

### 1. Start the Backend API Server
Navigate to the `backend` directory, activate the virtual environment, and run:
```bash
python -m uvicorn app.main:app --reload
```
The interactive API documentation will be available at `http://localhost:8000/docs`.

### 2. Start the Frontend Dev Server
Navigate to the `frontend` directory and run:
```bash
npm run dev
```
Open `http://localhost:5173` in your browser to interact with the application.

---

## 🔌 API Endpoints
* **`POST /api/v1/upload`**: Takes a multi-part form file, runs OCR, and extracts Simplified summaries.
* **`POST /api/v1/chat/`**: Communicates with the RAG-grounded Lands Act Chatbot.
* **`POST /api/v1/ask`**: Executes document analysis and maps provisions to constitutional articles.
* **`GET /api/v1/legal/sections`**: Lists active sections of Nepal's Lands Act.
* **`GET /api/v1/advisor/marketplace/list`**: Returns verified advocates filtered by district and language.
* **`POST /api/v1/voice/query`**: Queries the voice assistant service layer.

---

## 🧪 Running Verification Tests
To run unit and integration tests, move to the `backend` folder and run:
```bash
python -m unittest discover -s tests
```

---

## 🔮 Future Improvements
* **Local Offline Translation**: Support offline translations for scenarios with no internet connectivity.
* **Handwritten OCR Recognition**: Integrate advanced models to recognize hand-drafted Nepali deeds common in rural registries.
* **Real-time Audio Input**: Support microphone speech-to-text queries directly from the chat interface.

---

## 👥 Team / Contributors
Built for the CodeFest Hackathon:
Team Soil Avengers
* **Nitu Kumari Purbey**
* **Rebika Parajuli**
* **Anjal Poudel**

---

## 📚 Acknowledgments & References
* **Nepal Law Commission**: Baseline publisher of Nepalese legal documents.
* **Lands Act, 2021 (1964)**: Reference legislation for our retrieval dataset.
* **Constitution of Nepal**: Reference source for mapping rights protections.
