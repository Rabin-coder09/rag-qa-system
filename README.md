# RAG-Based Question Answering System

A FastAPI application that enables users to upload documents (PDF/TXT) 
and ask questions using Retrieval-Augmented Generation (RAG).

## Tech Stack
- FastAPI + Uvicorn
- Sentence Transformers (all-MiniLM-L6-v2)
- FAISS (vector store)
- Groq LLM (llama-3.3-70b-versatile)
- Python 3.11

## Setup

### 1. Clone the repository
git clone https://github.com/Rabin-coder09/rag-qa-system.git
cd rag-qa-system

### 2. Create virtual environment
py -3.11 -m venv venv
venv\Scripts\activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Configure API keys
Create a .env file:
GROQ_API_KEY=your_groq_key_here

### 5. Run the server
uvicorn main:app --reload

### 6. Open Swagger UI
http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/upload | Upload PDF or TXT |
| GET | /api/v1/status/{id} | Check processing status |
| GET | /api/v1/documents | List all documents |
| POST | /api/v1/query | Ask a question |
| GET | /health | Health check |

## Workflow
1. Upload a document (PDF or TXT)
2. Wait for status to become "ready"
3. Ask questions about the document

## Rate Limiting
10 requests per minute per IP address.