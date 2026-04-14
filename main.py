import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.routes import upload, query

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="RAG-Based Question Answering System",
    description="""
    Upload PDF/TXT documents and ask questions using Retrieval-Augmented Generation.

    ## Workflow
    1. **POST /api/v1/upload** → Upload your document (PDF or TXT)
    2. **GET /api/v1/status/{document_id}** → Wait until status is 'ready'
    3. **POST /api/v1/query** → Ask your question!
    """,
    version="1.0.0"
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Include routes
app.include_router(upload.router, prefix="/api/v1")
app.include_router(query.router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "RAG QA System is running!",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}