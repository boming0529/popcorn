"""Use case for searching knowledge base."""
from typing import List

from src.shared.config import get_settings
from src.shared.infrastructure import OpenAIClient
from src.shared.utils import get_logger
from ..domain.entities import KnowledgeSearchResult
from ..domain.interfaces import IKnowledgeRepository

logger = get_logger(__name__)


class SearchKnowledgeUseCase:
    """Use case for searching knowledge base."""
    
    def __init__(
        self,
        repository: IKnowledgeRepository,
        embedding_client: OpenAIClient,
    ):
        """Initialize use case.
        
        Args:
            repository: Knowledge repository
            embedding_client: Client for creating embeddings
        """
        self.repository = repository
        self.embedding_client = embedding_client
        self.settings = get_settings()
    
    async def execute(
        self,
        query: str,
        top_k: int = None,
        threshold: float = None,
    ) -> List[KnowledgeSearchResult]:
        """Search knowledge base for relevant chunks.
        
        Args:
            query: Search query text
            top_k: Number of results to return (default from settings)
            threshold: Minimum similarity threshold (default from settings)
            
        Returns:
            List of search results with similarity scores
        """
        top_k = top_k or self.settings.rag_top_k
        threshold = threshold or self.settings.rag_similarity_threshold
        
        logger.info(f"Searching knowledge base: query='{query[:50]}...', top_k={top_k}")
        
        # Create embedding for query
        query_embedding = await self.embedding_client.create_embedding(query)
        
        # Search for similar chunks
        results = await self.repository.search_similar(
            query_embedding=query_embedding,
            top_k=top_k,
            threshold=threshold,
        )
        
        logger.info(f"Found {len(results)} relevant chunks")
        
        for i, result in enumerate(results):
            logger.debug(
                f"Result {i+1}: similarity={result.similarity:.3f}, "
                f"content='{result.chunk.content[:100]}...'"
            )
        
        return results
