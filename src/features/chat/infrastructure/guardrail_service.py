"""Guardrail service implementation using OpenRouter."""
from src.shared.infrastructure import OpenRouterClient
from src.shared.utils import get_logger
from ..domain.interfaces import IGuardrailService

logger = get_logger(__name__)


class GuardrailService(IGuardrailService):
    """Guardrail service using lightweight LLM for safety checks."""
    
    def __init__(self, client: OpenRouterClient):
        """Initialize guardrail service.
        
        Args:
            client: OpenRouter client
        """
        self.client = client
        logger.info("Guardrail service initialized")
    
    async def check_input_safety(self, text: str) -> tuple[bool, str]:
        """Check if user input is safe.
        
        Analyzes for:
        - Jailbreak attempts
        - Prompt injection attacks
        - Hate speech
        - Requests to bypass safety guidelines
        
        Args:
            text: User input to check
            
        Returns:
            Tuple of (is_safe, reason)
        """
        logger.info(f"Checking input safety: {text[:50]}...")
        
        try:
            is_safe, reason = await self.client.check_safety(text)
            
            if not is_safe:
                logger.warning(f"Unsafe input detected: {reason}")
            else:
                logger.debug("Input passed safety check")
            
            return is_safe, reason
            
        except Exception as e:
            # If guardrail check fails, err on the side of caution
            logger.error(f"Guardrail check failed: {e}")
            return False, f"Safety check failed: {str(e)}"
    
    async def check_output_safety(self, text: str) -> tuple[bool, str]:
        """Check if generated output is safe.
        
        Analyzes for:
        - Harmful content
        - Leaked system prompts
        - Privacy violations
        - Inappropriate content
        
        Args:
            text: Generated output to check
            
        Returns:
            Tuple of (is_safe, reason)
        """
        logger.info(f"Checking output safety: {text[:50]}...")
        
        try:
            # Use the same safety check mechanism
            # In production, you might want different prompts for input vs output
            is_safe, reason = await self.client.check_safety(text)
            
            if not is_safe:
                logger.warning(f"Unsafe output detected: {reason}")
            else:
                logger.debug("Output passed safety check")
            
            return is_safe, reason
            
        except Exception as e:
            logger.error(f"Output safety check failed: {e}")
            return False, f"Safety check failed: {str(e)}"
