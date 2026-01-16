"""Chat domain interfaces."""
from abc import ABC, abstractmethod


class IGuardrailService(ABC):
    """Interface for guardrail service."""
    
    @abstractmethod
    async def check_input_safety(self, text: str) -> tuple[bool, str]:
        """Check if input text is safe.
        
        Args:
            text: Input text to check
            
        Returns:
            Tuple of (is_safe, reason)
        """
        pass
    
    @abstractmethod
    async def check_output_safety(self, text: str) -> tuple[bool, str]:
        """Check if output text is safe.
        
        Args:
            text: Output text to check
            
        Returns:
            Tuple of (is_safe, reason)
        """
        pass
