# LAMKA-XAI: Location-Aware Multilingual Knowledge Assistant with Explainable AI

A full-stack AI assistant that provides location-aware, multilingual responses about Indian government schemes with explainable AI features.

## 🚀 Features

- **Multilingual Support**: English, Hindi (हिन्दी), Telugu (తెలుగు)
- **Location-Aware**: Responses tailored to user's state/city
- **Explainable AI**: Chain-of-Thought reasoning with source citations
- **RAG Architecture**: Retrieval-Augmented Generation for accurate responses
- **Modern UI**: React + Tailwind CSS chat interface

## 📋 Prerequisites

- Python 3.9+
- Node.js 18+
- Groq API Key (free at https://console.groq.com)

## 🛠️ Installation

### 1. Backend Setup

```bash
cd backend
# Create virtual environment
py -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# Ingest knowledge base
py knowledge/ingest.py

# Start server
py main.py
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```
### 3. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
LAMKA-XAI/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── agents/
│   │   ├── language_agent.py   # Language detection & translation
│   │   ├── location_agent.py   # GPS/IP location handling
│   │   ├── retrieval_agent.py  # RAG with ChromaDB
│   │   ├── llm_agent.py        # Groq LLM integration
│   │   └── xai_agent.py        # Explainability generation
│   ├── models/
│   │   ├── schemas.py          # Pydantic models
│   │   └── database.py         # SQLite/PostgreSQL models
│   ├── knowledge/
│   │   ├── schemes_data.py     # Government schemes data
│   │   ├── ingest.py           # Vector DB ingestion
│   │   └── vector_store.py     # ChromaDB utilities
│   └── utils/
│       └── prompts.py          # LLM prompt templates
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main application
│   │   ├── components/         # React components
│   │   └── services/           # API client
│   └── package.json
└── README.md
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/query` | POST | Process user query |
| `/api/health` | GET | System health check |
| `/api/stats` | GET | Knowledge base statistics |
| `/api/schemes` | GET | List available schemes |
| `/api/detect-location` | POST | Detect user location |

### Query Example

```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is Rythu Bandhu scheme?",
    "location": {"state": "Telangana", "city": "Hyderabad"},
    "include_explanation": true
  }'
```

## 🌐 Supported Languages

| Language | Code | Example Query |
|----------|------|---------------|
| English | en | "What is PM Kisan?" |
| Hindi | hi | "पीएम किसान क्या है?" |
| Telugu | te | "పీఎం కిసాన్ అంటే ఏమిటి?" |

## 📊 Knowledge Base

Current schemes included:

**Telangana State:**
- Rythu Bandhu
- Rythu Bima
- Kalyana Lakshmi / Shadi Mubarak
- KCR Kit

**Andhra Pradesh:**
- YSR Rythu Bharosa
- Amma Vodi

**Central Government:**
- PM Kisan Samman Nidhi
- PM Awas Yojana
- Ayushman Bharat
- PM Ujjwala Yojana
- Sukanya Samriddhi Yojana
- Atal Pension Yojana
- PM Jan Dhan Yojana

### Expanding the Knowledge Base

Edit `backend/knowledge/schemes_data.py` to add more schemes, then run:

```bash
python knowledge/ingest.py
```

## 🧠 Architecture

```
User Query (Multilingual)
         │
         ▼
┌─────────────────────┐
│  Language Agent     │ ← Detect language, translate if needed
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│  Location Agent     │ ← Get user location context
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│  Retrieval Agent    │ ← RAG: Search ChromaDB for relevant docs
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│  LLM Agent (Groq)   │ ← Generate response with CoT reasoning
└─────────────────────┘
         │
         ▼
┌─────────────────────┐
│  XAI Agent          │ ← Generate explanation & confidence
└─────────────────────┘
         │
         ▼
    Response (Translated if needed)
```

## 🔧 Configuration

Edit `backend/.env`:

```env
GROQ_API_KEY=your_api_key_here
DATABASE_URL=sqlite:///./lamka_xai.db
DEBUG=True
```

## 📝 License

MIT License - Built for educational purposes.

## 👥 Team

- Batch 45, B.Tech AIML, Section Beta
- Malla Reddy University
- Guide: Ch. Manasa
