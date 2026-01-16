"""Knowledge domain entities."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class KnowledgeChunk(BaseModel):
    """Knowledge chunk entity."""
    
    id: UUID = Field(default_factory=uuid4)
    content: str
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        from_attributes = True


class KnowledgeSearchResult(BaseModel):
    """Search result with similarity score."""
    
    chunk: KnowledgeChunk
    similarity: float
    
    class Config:
        from_attributes = True
