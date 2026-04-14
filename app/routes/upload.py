import uuid
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.models import UploadResponse, DocumentStatus
from app.document_processor import DocumentProcessor
from app.vector_store import vector_store
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

processing_jobs: dict = {}

processor = DocumentProcessor(
    chunk_size=settings.CHUNK_SIZE,
    chunk_overlap=settings.CHUNK_OVERLAP
)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
MAX_FILE_SIZE_MB = 10


async def process_document_background(document_id: str, file_path: str, filename: str):
    try:
        processing_jobs[document_id]["status"] = "processing"
        logger.info(f"Starting background processing for {filename}")

        loop = asyncio.get_event_loop()
        chunks = await loop.run_in_executor(None, processor.process_document, file_path)

        if not chunks:
            raise ValueError("No text could be extracted from document")

        chunk_count = await loop.run_in_executor(
            None, vector_store.add_document, document_id, chunks
        )

        processing_jobs[document_id].update({
            "status": "ready",
            "chunks_count": chunk_count,
            "completed_at": datetime.now().isoformat()
        })
        logger.info(f"Document {document_id} ready with {chunk_count} chunks")

    except Exception as e:
        logger.error(f"Background processing failed for {document_id}: {e}")
        processing_jobs[document_id].update({
            "status": "failed",
            "error": str(e)
        })


@router.post("/upload", response_model=UploadResponse, tags=["Documents"])
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(..., description="Upload a PDF or TXT file")
):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{suffix}'. Allowed: {ALLOWED_EXTENSIONS}"
        )

    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"File too large ({size_mb:.1f}MB). Max allowed: {MAX_FILE_SIZE_MB}MB"
        )

    document_id = str(uuid.uuid4())[:8]

    save_path = Path(settings.UPLOAD_DIR) / f"{document_id}{suffix}"
    with open(save_path, "wb") as f:
        f.write(content)

    processing_jobs[document_id] = {
        "status": "queued",
        "filename": file.filename,
        "uploaded_at": datetime.now().isoformat()
    }

    background_tasks.add_task(
        process_document_background, document_id, str(save_path), file.filename
    )

    return UploadResponse(
        document_id=document_id,
        filename=file.filename,
        status="queued",
        message=f"Document queued for processing. Use GET /status/{document_id} to check readiness."
    )


@router.get("/status/{document_id}", response_model=DocumentStatus, tags=["Documents"])
async def get_document_status(document_id: str):
    if document_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Document ID not found")

    job = processing_jobs[document_id]
    return DocumentStatus(
        document_id=document_id,
        filename=job.get("filename", "unknown"),
        status=job["status"],
        chunks_count=job.get("chunks_count"),
        error=job.get("error")
    )


@router.get("/documents", tags=["Documents"])
async def list_documents():
    return {
        "documents": list(processing_jobs.values()),
        "total": len(processing_jobs)
    }