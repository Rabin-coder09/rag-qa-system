import time
import logging
from fastapi import APIRouter, HTTPException
from app.models import QueryRequest, QueryResponse
from app.vector_store import vector_store
from app.llm_handler import llm_handler
from app.routes.upload import processing_jobs

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/query", response_model=QueryResponse, tags=["Query"])
async def query_documents(request: QueryRequest):
    start_time = time.time()

    if request.document_id:
        if request.document_id not in processing_jobs:
            raise HTTPException(status_code=404, detail="Document not found")

        job_status = processing_jobs[request.document_id]["status"]
        if job_status != "ready":
            raise HTTPException(
                status_code=409,
                detail=f"Document is not ready yet. Current status: '{job_status}'. "
                       f"Please wait and check /status/{request.document_id}"
            )

    ready_docs = [d for d, info in processing_jobs.items() if info["status"] == "ready"]
    if not ready_docs:
        raise HTTPException(
            status_code=404,
            detail="No documents are ready for querying. Please upload and wait for processing."
        )

    try:
        if request.document_id:
            results = vector_store.search(
                request.document_id, request.question, request.top_k
            )
            searched_doc_id = request.document_id
        else:
            results = vector_store.search_all(request.question, request.top_k)
            searched_doc_id = None
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No relevant content found for your question."
        )

    scores = [r["score"] for r in results]
    logger.info(f"Query: '{request.question[:50]}' | "
                f"Scores: {[f'{s:.3f}' for s in scores]}")

    context_chunks = [r["chunk"] for r in results]
    answer = llm_handler.generate_answer(request.question, context_chunks)

    latency_ms = (time.time() - start_time) * 1000
    logger.info(f"Total query latency: {latency_ms:.1f}ms")

    return QueryResponse(
        answer=answer,
        sources=[r["chunk"][:200] + "..." for r in results],
        similarity_scores=scores,
        latency_ms=round(latency_ms, 2),
        document_id=searched_doc_id
    )