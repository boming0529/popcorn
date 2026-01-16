"""API routes for chat feature."""
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.shared.domain.exceptions import AppException, GuardrailException
from src.shared.infrastructure import OpenAIClient, OpenRouterClient, get_db
from src.shared.utils import get_logger
from src.features.knowledge.infrastructure.repository import KnowledgeRepository
from src.features.knowledge.use_cases import SearchKnowledgeUseCase
from .domain.entities import ChatMessage, ChatRequest, ChatResponse
from .infrastructure.guardrail_service import GuardrailService
from .use_cases import ChatCompletionUseCase, ChatStreamUseCase

logger = get_logger(__name__)
router = APIRouter(prefix="/api/chat", tags=["chat"])


# Request/Response Models
class ChatRequestModel(BaseModel):
    """Request model for chat."""
    message: str
    session_id: Optional[str] = None
    history: List[dict] = []
    use_rag: bool = True


# Dependency injection
async def get_chat_completion_use_case(db=Depends(get_db)):
    """Get chat completion use case."""
    async with db as session:
        # Initialize services
        guardrail_service = GuardrailService(OpenRouterClient())
        
        repository = KnowledgeRepository(session)
        embedding_client = OpenAIClient()
        search_use_case = SearchKnowledgeUseCase(repository, embedding_client)
        
        generation_client = OpenRouterClient()
        
        yield ChatCompletionUseCase(
            guardrail_service,
            search_use_case,
            generation_client,
        )


async def get_chat_stream_use_case(db=Depends(get_db)):
    """Get chat stream use case."""
    async with db as session:
        # Initialize services
        guardrail_service = GuardrailService(OpenRouterClient())
        
        repository = KnowledgeRepository(session)
        embedding_client = OpenAIClient()
        search_use_case = SearchKnowledgeUseCase(repository, embedding_client)
        
        generation_client = OpenRouterClient()
        
        yield ChatStreamUseCase(
            guardrail_service,
            search_use_case,
            generation_client,
        )


# API Endpoints
@router.post("/message", response_model=ChatResponse)
async def chat_message(
    request: ChatRequestModel,
    use_case: ChatCompletionUseCase = Depends(get_chat_completion_use_case),
):
    """Send a chat message and get a complete response.
    
    Args:
        request: Chat request
        use_case: Injected use case
        
    Returns:
        Chat response with sources
    """
    try:
        # Convert history to ChatMessage objects
        history = [
            ChatMessage(**msg) if isinstance(msg, dict) else msg
            for msg in request.history
        ]
        
        chat_request = ChatRequest(
            message=request.message,
            session_id=request.session_id,
            history=history,
            use_rag=request.use_rag,
        )
        
        response = await use_case.execute(chat_request)
        return response
        
    except GuardrailException as e:
        logger.warning(f"Guardrail violation: {e.message}")
        raise HTTPException(status_code=400, detail={
            "error": "content_policy_violation",
            "message": e.message,
            "reason": e.reason,
        })
    except AppException as e:
        logger.error(f"Chat error: {e.message}")
        raise HTTPException(status_code=400, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error during chat: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/stream")
async def chat_stream(
    request: ChatRequestModel,
    use_case: ChatStreamUseCase = Depends(get_chat_stream_use_case),
):
    """Send a chat message and get a streaming response.
    
    Args:
        request: Chat request
        use_case: Injected use case
        
    Returns:
        StreamingResponse with Server-Sent Events
    """
    try:
        # Convert history to ChatMessage objects
        history = [
            ChatMessage(**msg) if isinstance(msg, dict) else msg
            for msg in request.history
        ]
        
        chat_request = ChatRequest(
            message=request.message,
            session_id=request.session_id,
            history=history,
            use_rag=request.use_rag,
        )
        
        async def event_generator():
            """Generate SSE events."""
            try:
                async for chunk in use_case.execute(chat_request):
                    # Format as SSE
                    data = json.dumps({"type": "chunk", "content": chunk})
                    yield f"data: {data}\n\n"
                
                # Send completion event
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                
            except GuardrailException as e:
                logger.warning(f"Guardrail violation during streaming: {e.message}")
                error_data = json.dumps({
                    "type": "error",
                    "error": "content_policy_violation",
                    "message": e.message,
                    "reason": e.reason,
                })
                yield f"data: {error_data}\n\n"
                
            except Exception as e:
                logger.error(f"Error during streaming: {e}")
                error_data = json.dumps({
                    "type": "error",
                    "error": "generation_failed",
                    "message": str(e),
                })
                yield f"data: {error_data}\n\n"
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to initialize streaming: {e}")
        raise HTTPException(status_code=500, detail="Failed to initialize streaming")


@router.get("/health")
async def health_check():
    """Health check endpoint for chat service."""
    return {
        "status": "healthy",
        "service": "chat",
        "features": ["rag", "guardrails", "streaming"]
    }
