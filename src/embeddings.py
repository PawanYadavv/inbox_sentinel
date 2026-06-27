"""
Embedding utilities for Inbox Sentinel.
Creates vector representations of email text using OpenAI embeddings.
"""

from typing import List

from openai import OpenAI

from src.config import get_settings

settings = get_settings()
openai_client = OpenAI(api_key=settings.openai_api_key)

EMBEDDING_MODEL = "text-embedding-3-small"


class EmbeddingService:
    """Create embeddings for text content."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name

    def embed_text(self, texts: List[str]) -> List[List[float]]:
        """Convert a list of texts into vector embeddings."""
        response = openai_client.embeddings.create(model=self.model_name, input=texts)
        return [item.embedding for item in response.data]
