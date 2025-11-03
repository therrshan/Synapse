from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import redis
from app.config import settings
from app.utils.logger import logger


@dataclass
class ConversationMessage:
    """Single message in a conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    model_used: Optional[str] = None
    tokens_used: Optional[int] = None
    latency_ms: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for storage."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ConversationMessage':
        """Create from dictionary."""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


class ConversationMemory:
    """
    Manages conversation history using Redis.
    Supports multi-turn conversations with context.
    """
    
    def __init__(self):
        try:
            self.redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Redis connection established")
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}. Using in-memory storage.")
            self.redis_client = None
            self._memory_store: Dict[str, List[ConversationMessage]] = {}
    
    def _get_key(self, session_id: str) -> str:
        """Generate Redis key for session."""
        return f"conversation:{session_id}"
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        model_used: Optional[str] = None,
        tokens_used: Optional[int] = None,
        latency_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ConversationMessage:
        """
        Add a message to the conversation history.
        
        Args:
            session_id: Unique session identifier
            role: "user" or "assistant"
            content: Message content
            model_used: Model that generated response (for assistant messages)
            tokens_used: Token count
            latency_ms: Response latency
            metadata: Additional metadata
        """
        message = ConversationMessage(
            role=role,
            content=content,
            timestamp=datetime.now(),
            model_used=model_used,
            tokens_used=tokens_used,
            latency_ms=latency_ms,
            metadata=metadata or {}
        )
        
        if self.redis_client:
            try:
                key = self._get_key(session_id)
                # Store as JSON
                self.redis_client.rpush(key, json.dumps(message.to_dict()))
                # Set expiration (7 days)
                self.redis_client.expire(key, 7 * 24 * 60 * 60)
                logger.info(f"Message added to session {session_id}")
            except Exception as e:
                logger.error(f"Failed to store message in Redis: {e}")
        else:
            # In-memory fallback
            if session_id not in self._memory_store:
                self._memory_store[session_id] = []
            self._memory_store[session_id].append(message)
        
        return message
    
    def get_history(
        self,
        session_id: str,
        limit: Optional[int] = None
    ) -> List[ConversationMessage]:
        """
        Get conversation history for a session.
        
        Args:
            session_id: Session identifier
            limit: Maximum number of messages to return (most recent)
        """
        if self.redis_client:
            try:
                key = self._get_key(session_id)
                # Get messages
                if limit:
                    messages_json = self.redis_client.lrange(key, -limit, -1)
                else:
                    messages_json = self.redis_client.lrange(key, 0, -1)
                
                messages = [
                    ConversationMessage.from_dict(json.loads(msg))
                    for msg in messages_json
                ]
                return messages
            except Exception as e:
                logger.error(f"Failed to retrieve history from Redis: {e}")
                return []
        else:
            # In-memory fallback
            messages = self._memory_store.get(session_id, [])
            if limit:
                return messages[-limit:]
            return messages
    
    def get_context_window(
        self,
        session_id: str,
        max_tokens: int = 4000
    ) -> List[ConversationMessage]:
        """
        Get recent messages that fit within token budget.
        
        Args:
            session_id: Session identifier
            max_tokens: Maximum tokens to include
        """
        history = self.get_history(session_id)
        
        # Simple approximation: ~4 chars per token
        context = []
        total_tokens = 0
        
        # Start from most recent
        for message in reversed(history):
            estimated_tokens = len(message.content) // 4
            if total_tokens + estimated_tokens > max_tokens:
                break
            context.insert(0, message)
            total_tokens += estimated_tokens
        
        return context
    
    def clear_session(self, session_id: str) -> bool:
        """Clear all messages for a session."""
        if self.redis_client:
            try:
                key = self._get_key(session_id)
                self.redis_client.delete(key)
                logger.info(f"Cleared session {session_id}")
                return True
            except Exception as e:
                logger.error(f"Failed to clear session: {e}")
                return False
        else:
            if session_id in self._memory_store:
                del self._memory_store[session_id]
                return True
            return False
    
    def get_session_stats(self, session_id: str) -> Dict[str, Any]:
        """Get statistics for a session."""
        history = self.get_history(session_id)
        
        if not history:
            return {
                "message_count": 0,
                "total_tokens": 0,
                "total_cost": 0.0,
                "models_used": []
            }
        
        total_tokens = sum(msg.tokens_used or 0 for msg in history)
        models_used = list(set(
            msg.model_used for msg in history 
            if msg.model_used
        ))
        
        return {
            "message_count": len(history),
            "total_tokens": total_tokens,
            "models_used": models_used,
            "first_message": history[0].timestamp.isoformat(),
            "last_message": history[-1].timestamp.isoformat()
        }


# Global memory instance
memory = ConversationMemory()