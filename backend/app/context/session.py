import uuid
from typing import Optional, Dict, Any
from datetime import datetime
from app.context.memory import memory
from app.utils.logger import logger


class SessionManager:
    """
    Manages user sessions and conversation contexts.
    """
    
    def create_session(self) -> str:
        """Create a new session and return session ID."""
        session_id = str(uuid.uuid4())
        logger.info(f"Created new session: {session_id}")
        return session_id
    
    def get_conversation_context(
        self,
        session_id: str,
        max_messages: int = 10
    ) -> str:
        """
        Get formatted conversation context for model prompting.
        
        Args:
            session_id: Session identifier
            max_messages: Maximum number of recent messages to include
            
        Returns:
            Formatted context string
        """
        history = memory.get_history(session_id, limit=max_messages)
        
        if not history:
            return ""
        
        # Format as conversation
        context_parts = []
        for msg in history:
            prefix = "User" if msg.role == "user" else "Assistant"
            context_parts.append(f"{prefix}: {msg.content}")
        
        return "\n".join(context_parts)
    
    def add_user_message(
        self,
        session_id: str,
        content: str
    ) -> None:
        """Add user message to session."""
        memory.add_message(
            session_id=session_id,
            role="user",
            content=content
        )
    
    def add_assistant_message(
        self,
        session_id: str,
        content: str,
        model_used: str,
        tokens_used: int,
        latency_ms: float,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add assistant response to session."""
        memory.add_message(
            session_id=session_id,
            role="assistant",
            content=content,
            model_used=model_used,
            tokens_used=tokens_used,
            latency_ms=latency_ms,
            metadata=metadata
        )
    
    def clear_session(self, session_id: str) -> bool:
        """Clear session history."""
        return memory.clear_session(session_id)
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session statistics and info."""
        stats = memory.get_session_stats(session_id)
        return {
            "session_id": session_id,
            **stats
        }


# Global session manager
session_manager = SessionManager()