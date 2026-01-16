"""Knowledge domain interfaces."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from .entities import KnowledgeChunk, KnowledgeSearchResult


class IKnowledgeRepository(ABC):
    """Interface for knowledge repository."""
    
    @abstractmethod
    async def create(self, chunk: KnowledgeChunk) -> KnowledgeChunk:
        """Create a new knowledge chunk."""
        pass
    
    @abstractmethod
    async def get_by_id(self, chunk_id: UUID) -> Optional[KnowledgeChunk]:
        """Get a knowledge chunk by ID."""
        pass
    
    @abstractmethod
    async def search_similar(
        self,
        query_embedding: List[float],
        top_k: int = 3,
        threshold: float = 0.7
    ) -> List[KnowledgeSearchResult]:
        """Search for similar chunks using vector similarity."""
        pass
    
    @abstractmethod
    async def delete(self, chunk_id: UUID) -> bool:
        """Delete a knowledge chunk."""
        pass
    
    @abstractmethod
    async def count(self) -> int:
        """Count total knowledge chunks."""
        pass
