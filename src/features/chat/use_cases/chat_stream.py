"""Use case for streaming chat completion."""
from typing import AsyncGenerator, List

from src.shared.domain.exceptions import GuardrailException
from src.shared.infrastructure import OpenRouterClient
from src.shared.utils import get_logger
from src.features.knowledge.use_cases import SearchKnowledgeUseCase
from ..domain.entities import ChatMessage, ChatRequest
from ..domain.interfaces import IGuardrailService

logger = get_logger(__name__)


class ChatStreamUseCase:
    """Use case for streaming chat completion with RAG and guardrails."""
    
    def __init__(
        self,
        guardrail_service: IGuardrailService,
        search_use_case: SearchKnowledgeUseCase,
        generation_client: OpenRouterClient,
    ):
        """Initialize use case.
        
        Args:
            guardrail_service: Service for safety checks
            search_use_case: Use case for knowledge search
            generation_client: Client for text generation
        """
        self.guardrail = guardrail_service
        self.search = search_use_case
        self.generator = generation_client
    
    async def execute(self, request: ChatRequest) -> AsyncGenerator[str, None]:
        """Execute streaming chat completion pipeline.
        
        Pipeline:
        1. Input Guardrail Check
        2. RAG Retrieval (if enabled)
        3. Stream LLM Generation
        
        Args:
            request: Chat request
            
        Yields:
            Text chunks from the LLM
            
        Raises:
            GuardrailException: If content is unsafe
        """
        logger.info(f"Processing streaming chat request: {request.message[:50]}...")
        
        # Step 1: Input Guardrail
        is_safe, reason = await self.guardrail.check_input_safety(request.message)
        if not is_safe:
            raise GuardrailException(
                f"Your message was flagged as potentially unsafe: {reason}",
                reason=reason
            )
        
        # Step 2: RAG Retrieval
        context_chunks = []
        
        if request.use_rag:
            try:
                search_results = await self.search.execute(request.message)
                context_chunks = [result.chunk.content for result in search_results]
                logger.info(f"Retrieved {len(context_chunks)} relevant chunks")
            except Exception as e:
                logger.warning(f"RAG search failed: {e}. Continuing without context.")
        
        # Step 3: Build Messages
        messages = self._build_messages(
            user_message=request.message,
            context_chunks=context_chunks,
            history=request.history,
        )
        
        # Step 4: Stream Generation
        logger.info("Starting streaming generation")
        
        try:
            async for chunk in self.generator.generate_chat_completion_stream(
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            ):
                yield chunk
                
        except Exception as e:
            logger.error(f"Streaming generation failed: {e}")
            raise
        
        logger.info("Streaming completed")
    
    def _build_messages(
        self,
        user_message: str,
        context_chunks: List[str],
        history: List[ChatMessage],
    ) -> List[dict]:
        """Build message list for LLM.
        
        Args:
            user_message: Current user message
            context_chunks: Retrieved knowledge chunks
            history: Conversation history
            
        Returns:
            List of message dicts
        """
        messages = []
        
        # System prompt
        system_prompt = (
            "You are a helpful AI assistant. "
            "Answer questions accurately and concisely. "
        )
        
        if context_chunks:
            context_text = "\n\n".join(context_chunks)
            system_prompt += (
                f"\n\nYou have access to the following context information:\n\n"
                f"{context_text}\n\n"
                f"Use this context to answer questions when relevant. "
                f"If the context doesn't contain relevant information, "
                f"you can still provide a helpful response based on your knowledge."
            )
        
        messages.append({"role": "system", "content": system_prompt})
        
        # Add conversation history (last 5 messages)
        for msg in history[-5:]:
            messages.append({
                "role": msg.role.value if hasattr(msg.role, 'value') else msg.role,
                "content": msg.content
            })
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        return messages
