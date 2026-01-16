"""Use case for ingesting knowledge into the database."""
import re
from typing import Any, Dict, List
from uuid import uuid4

from src.shared.domain.exceptions import ValidationException
from src.shared.infrastructure import OpenAIClient
from src.shared.utils import get_logger
from ..domain.entities import KnowledgeChunk
from ..domain.interfaces import IKnowledgeRepository

logger = get_logger(__name__)


class IngestKnowledgeUseCase:
    """Use case for ingesting text into knowledge base."""
    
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
    
    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks.
        
        Args:
            text: Input text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        if not text:
            return []
        
        # Simple chunking by character count
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence ending
                for delimiter in ['. ', '! ', '? ', '\n']:
                    last_delimiter = text.rfind(delimiter, start, end)
                    if last_delimiter != -1:
                        end = last_delimiter + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap if end - overlap > start else end
        
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks
    
    async def execute(
        self,
        content: str,
        metadata: Dict[str, Any] = None,
        chunk_size: int = 500,
    ) -> List[KnowledgeChunk]:
        """Ingest text content into knowledge base.
        
        Args:
            content: Text content to ingest
            metadata: Optional metadata about the content
            chunk_size: Size of each chunk in characters
            
        Returns:
            List of created knowledge chunks
            
        Raises:
            ValidationException: If content is invalid
        """
        if not content or not content.strip():
            raise ValidationException("Content cannot be empty")
        
        logger.info(f"Ingesting knowledge: {len(content)} characters")
        
        # Split into chunks
        text_chunks = self._chunk_text(content, chunk_size=chunk_size)
        
        if not text_chunks:
            raise ValidationException("No valid chunks generated from content")
        
        # Create embeddings for all chunks
        embeddings = await self.embedding_client.create_embeddings_batch(text_chunks)
        
        # Create knowledge chunks
        created_chunks = []
        for i, (text, embedding) in enumerate(zip(text_chunks, embeddings)):
            chunk_metadata = metadata.copy() if metadata else {}
            chunk_metadata.update({
                "chunk_index": i,
                "total_chunks": len(text_chunks),
            })
            
            chunk = KnowledgeChunk(
                id=uuid4(),
                content=text,
                embedding=embedding,
                metadata=chunk_metadata,
            )
            
            created_chunk = await self.repository.create(chunk)
            created_chunks.append(created_chunk)
        
        logger.info(f"Successfully ingested {len(created_chunks)} knowledge chunks")
        return created_chunks
