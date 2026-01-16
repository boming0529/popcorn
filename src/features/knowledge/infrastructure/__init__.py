"""Infrastructure layer for knowledge feature."""
from .models import KnowledgeChunkModel
from .repository import KnowledgeRepository

__all__ = ["KnowledgeChunkModel", "KnowledgeRepository"]
