"""
Qdrant vector database client for Inbox Sentinel.
Handles storing and retrieving email embeddings for RAG context.
"""

import uuid
from typing import List, Dict, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models

from src.config import get_settings

settings = get_settings()


class QdrantService:
    """Wrapper around Qdrant client operations."""

    def __init__(self):
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection_name = settings.qdrant_collection_name
        self._initialize_collection()

    def _initialize_collection(self) -> None:
        """Create Qdrant collection if it does not exist."""
        if self.collection_name not in [col.name for col in self.client.get_collections().collections]:
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=qdrant_models.VectorParams(size=settings.qdrant_vector_size, distance=qdrant_models.Distance.COSINE),
                shard_number=1,
            )

    def store_embedding(self, point_id: str, embedding: List[float], metadata: Dict) -> None:
        """Store a single embedding with metadata."""
        try:
            uuid_id = uuid.UUID(point_id)
            valid_id = str(uuid_id)
        except ValueError:
            # Convert unsupported IDs like Gmail message IDs into deterministic UUIDs.
            valid_id = str(uuid.uuid5(uuid.NAMESPACE_OID, point_id))

        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                qdrant_models.PointStruct(id=valid_id, vector=embedding, payload=metadata)
            ],
        )

    def search_embeddings(self, query_embedding: List[float], top_k: int = 5, filter: Optional[qdrant_models.Filter] = None) -> List[Dict]:
        """Search embeddings in Qdrant and return top matches."""
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_embedding,
            query_filter=filter,
            limit=top_k,
            with_payload=True,
        )
        return [
            {
                'id': str(hit.id),
                'score': hit.score,
                'payload': hit.payload,
            }
            for hit in results.points
        ]

    def get_similar_context(self, query_embedding: List[float], company: str, top_k: int = 3) -> List[Dict]:
        """Retrieve context from Qdrant filtered by company."""
        try:
            company_filter = qdrant_models.Filter(
                must=[
                    qdrant_models.FieldCondition(
                        key='company',
                        match=qdrant_models.MatchValue(value=company),
                    )
                ]
            )
            return self.search_embeddings(query_embedding, top_k=top_k, filter=company_filter)
        except Exception as error:
            print(f"Qdrant retrieval failed: {error}")
            return []
