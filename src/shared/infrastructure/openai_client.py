"""OpenRouter API client for embeddings."""
from typing import List

from openai import AsyncOpenAI

from src.shared.config import get_settings
from src.shared.domain.exceptions import ExternalAPIException
from src.shared.utils import get_logger

logger = get_logger(__name__)


class OpenAIClient:
    """Client for embedding operations via OpenRouter."""
    
    def __init__(self):
        """Initialize embedding client using OpenRouter."""
        settings = get_settings()
        # Use OpenRouter for embeddings with OpenAI-compatible API
        self.client = AsyncOpenAI(
            api_key=settings.openrouter_api_key,
            base_url=settings.openrouter_base_url
        )
        self.embedding_model = settings.embedding_model_name
        self.embedding_dimension = settings.embedding_dimension
        logger.info(f"Embedding client initialized via OpenRouter with model: {self.embedding_model}")
    
    async def create_embedding(self, text: str) -> List[float]:
        """Create embedding vector for text.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
            
        Raises:
            ExternalAPIException: If API call fails
        """
        try:
            logger.debug(f"Creating embedding for text: {text[:100]}...")
            
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=text,
                encoding_format="float"
            )
            
            embedding = response.data[0].embedding
            logger.debug(f"Embedding created successfully, dimension: {len(embedding)}")
            
            return embedding
            
        except Exception as e:
            logger.error(f"Failed to create embedding: {e}")
            raise ExternalAPIException(str(e), "OpenRouter")
    
    async def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
            
        Raises:
            ExternalAPIException: If API call fails
        """
        try:
            logger.debug(f"Creating embeddings for {len(texts)} texts")
            
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=texts,
                encoding_format="float"
            )
            
            embeddings = [item.embedding for item in response.data]
            logger.debug(f"Created {len(embeddings)} embeddings successfully")
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Failed to create batch embeddings: {e}")
            raise ExternalAPIException(str(e), "OpenRouter")
