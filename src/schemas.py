"""
Pydantic schemas for Inbox Sentinel.
Used to validate AI output and email payload structure.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl


class EmailPayload(BaseModel):
    """Represents an incoming Gmail email payload."""
    message_id: str
    thread_id: str
    from_address: str = Field(..., alias='from')
    subject: str
    to: Optional[str] = None
    date: Optional[str] = None
    body: str
    snippet: Optional[str] = None

    class Config:
        allow_population_by_field_name = True


class ThreadEmail(BaseModel):
    """Represents a single email in thread history for RAG context."""
    message_id: str
    subject: str
    from_address: str
    date: Optional[str] = None
    body: str


class ClassificationResult(BaseModel):
    """Structured result returned by the AI classifier."""
    company: str
    role: Optional[str] = None
    category: str
    deadline: Optional[datetime] = None
    urgency: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    degraded: bool = False
    raw_response: Optional[dict] = None


class QdrantMetadata(BaseModel):
    """Metadata stored alongside embeddings in Qdrant."""
    email_id: int
    message_id: str
    company: str
    subject: str
    received_at: Optional[datetime] = None
