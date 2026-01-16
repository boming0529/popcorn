"""Chat domain entities."""
from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """Message role enum."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    """Chat message entity."""
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    """Chat request entity."""
    message: str
    session_id: Optional[str] = None
    history: List[ChatMessage] = Field(default_factory=list)
    use_rag: bool = True
    
    class Config:
        use_enum_values = True


class ChatResponse(BaseModel):
    """Chat response entity."""
    message: str
    sources: List[dict] = Field(default_factory=list)
    session_id: Optional[str] = None
    
    class Config:
        from_attributes = True
