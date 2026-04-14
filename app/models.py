from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500,
                          description="The question to ask about uploaded documents")
    document_id: Optional[str] = Field(None, description="Specific document ID to query")
    top_k: Optional[int] = Field(4, ge=1, le=10, description="Number of chunks to retrieve")


class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
    similarity_scores: list[float]
    latency_ms: float
    document_id: Optional[str]


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str
    chunks_created: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class DocumentStatus(BaseModel):
    document_id: str
    filename: str
    status: str
    chunks_count: Optional[int] = None
    error: Optional[str] = None