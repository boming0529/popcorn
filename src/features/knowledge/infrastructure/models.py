"""SQLAlchemy models for knowledge feature."""
from datetime import datetime
from uuid import uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from src.shared.infrastructure.database import Base


class KnowledgeChunkModel(Base):
    """SQLAlchemy model for knowledge_chunks table."""
    
    __tablename__ = "knowledge_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1536))
    chunk_metadata = Column("metadata", JSONB, default={})  # 使用 chunk_metadata 避免與 SQLAlchemy 的 metadata 衝突
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_entity(self):
        """Convert SQLAlchemy model to domain entity."""
        from ..domain.entities import KnowledgeChunk
        
        return KnowledgeChunk(
            id=self.id,
            content=self.content,
            embedding=self.embedding,
            metadata=self.chunk_metadata or {},
            created_at=self.created_at,
        )
