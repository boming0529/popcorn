"""Knowledge repository implementation."""
from typing import List, Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.domain.exceptions import DatabaseException
from src.shared.utils import get_logger
from ..domain.entities import KnowledgeChunk, KnowledgeSearchResult
from ..domain.interfaces import IKnowledgeRepository
from .models import KnowledgeChunkModel

logger = get_logger(__name__)


class KnowledgeRepository(IKnowledgeRepository):
    """PostgreSQL implementation of knowledge repository."""
    
    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session
    
    async def create(self, chunk: KnowledgeChunk) -> KnowledgeChunk:
        """Create a new knowledge chunk."""
        try:
            model = KnowledgeChunkModel(
                id=chunk.id,
                content=chunk.content,
                embedding=chunk.embedding,
                chunk_metadata=chunk.metadata,
                created_at=chunk.created_at,
            )
            
            self.session.add(model)
            await self.session.flush()
            await self.session.refresh(model)
            
            logger.info(f"Created knowledge chunk: {model.id}")
            return model.to_entity()
            
        except Exception as e:
            logger.error(f"Failed to create knowledge chunk: {e}")
            raise DatabaseException(f"Failed to create knowledge chunk: {e}")
    
    async def get_by_id(self, chunk_id: UUID) -> Optional[KnowledgeChunk]:
        """Get a knowledge chunk by ID."""
        try:
            result = await self.session.execute(
                select(KnowledgeChunkModel).where(KnowledgeChunkModel.id == chunk_id)
            )
            model = result.scalar_one_or_none()
            
            if model:
                return model.to_entity()
            return None
            
        except Exception as e:
            logger.error(f"Failed to get knowledge chunk: {e}")
            raise DatabaseException(f"Failed to get knowledge chunk: {e}")
    
    async def search_similar(
        self,
        query_embedding: List[float],
        top_k: int = 3,
        threshold: float = 0.7
    ) -> List[KnowledgeSearchResult]:
        """Search for similar chunks using cosine similarity."""
        try:
            # Using cosine distance (1 - cosine_similarity)
            # Lower distance = higher similarity
            distance = KnowledgeChunkModel.embedding.cosine_distance(query_embedding)
            
            query = (
                select(KnowledgeChunkModel, distance.label("distance"))
                .where(KnowledgeChunkModel.embedding.isnot(None))
                .order_by(distance)
                .limit(top_k)
            )
            
            result = await self.session.execute(query)
            rows = result.all()
            
            # Convert distance to similarity (1 - distance)
            # Filter by threshold
            results = []
            for model, distance in rows:
                similarity = 1.0 - distance
                if similarity >= threshold:
                    results.append(
                        KnowledgeSearchResult(
                            chunk=model.to_entity(),
                            similarity=similarity
                        )
                    )
            
            logger.info(f"Found {len(results)} similar chunks (threshold: {threshold})")
            return results
            
        except Exception as e:
            logger.error(f"Failed to search similar chunks: {e}")
            raise DatabaseException(f"Failed to search similar chunks: {e}")
    
    async def delete(self, chunk_id: UUID) -> bool:
        """Delete a knowledge chunk."""
        try:
            result = await self.session.execute(
                select(KnowledgeChunkModel).where(KnowledgeChunkModel.id == chunk_id)
            )
            model = result.scalar_one_or_none()
            
            if model:
                await self.session.delete(model)
                await self.session.flush()
                logger.info(f"Deleted knowledge chunk: {chunk_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete knowledge chunk: {e}")
            raise DatabaseException(f"Failed to delete knowledge chunk: {e}")
    
    async def count(self) -> int:
        """Count total knowledge chunks."""
        try:
            result = await self.session.execute(
                select(func.count(KnowledgeChunkModel.id))
            )
            count = result.scalar_one()
            return count
            
        except Exception as e:
            logger.error(f"Failed to count knowledge chunks: {e}")
            raise DatabaseException(f"Failed to count knowledge chunks: {e}")
