from typing import Optional
import re
from app.models.base import TaskCapability
from app.utils.logger import logger


class TaskClassifier:
    """
    Classifies user queries into task types.
    Uses rule-based heuristics (can be upgraded to ML model later).
    """
    
    def __init__(self):
        # Keywords for each task type
        self.code_keywords = [
            'code', 'function', 'class', 'debug', 'implement', 'algorithm',
            'python', 'javascript', 'typescript', 'java', 'c++', 'rust',
            'write a program', 'write code', 'script', 'api', 'bug',
            'syntax', 'error', 'compile', 'run', 'execute'
        ]
        
        self.rag_keywords = [
            'according to', 'based on the document', 'in the context',
            'from the knowledge base', 'what does the document say',
            'search for', 'find information about', 'lookup', 'retrieve'
        ]
        
        self.summarization_keywords = [
            'summarize', 'summary', 'tldr', 'brief', 'overview',
            'key points', 'main ideas', 'condense', 'shorten'
        ]
        
        self.reasoning_keywords = [
            'analyze', 'explain', 'why', 'how', 'reason', 'logic',
            'cause', 'effect', 'compare', 'evaluate', 'assess',
            'pros and cons', 'trade-offs', 'implications'
        ]
    
    def classify(self, query: str, context: Optional[dict] = None) -> TaskCapability:
        """
        Classify a user query into a task type.
        
        Args:
            query: User's input text
            context: Optional context (e.g., has_retrieved_docs, conversation_history)
            
        Returns:
            TaskCapability enum representing the task type
        """
        query_lower = query.lower()
        
        # Check for code-related queries
        if self._matches_keywords(query_lower, self.code_keywords):
            logger.info("Task classified as CODE", query_preview=query[:50])
            return TaskCapability.CODE
        
        # Check if RAG context is present or query mentions documents
        if context and context.get('has_retrieved_docs'):
            logger.info("Task classified as RAG (context present)", query_preview=query[:50])
            return TaskCapability.RAG
        
        if self._matches_keywords(query_lower, self.rag_keywords):
            logger.info("Task classified as RAG (keywords)", query_preview=query[:50])
            return TaskCapability.RAG
        
        # Check for summarization requests
        if self._matches_keywords(query_lower, self.summarization_keywords):
            logger.info("Task classified as SUMMARIZATION", query_preview=query[:50])
            return TaskCapability.SUMMARIZATION
        
        # Check for reasoning/analysis tasks
        if self._matches_keywords(query_lower, self.reasoning_keywords):
            logger.info("Task classified as REASONING", query_preview=query[:50])
            return TaskCapability.REASONING
        
        # Default to CHAT for general conversation
        logger.info("Task classified as CHAT (default)", query_preview=query[:50])
        return TaskCapability.CHAT
    
    def _matches_keywords(self, text: str, keywords: list[str]) -> bool:
        """Check if text contains any of the keywords."""
        for keyword in keywords:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text):
                return True
        return False
    
    def classify_with_confidence(
        self, 
        query: str, 
        context: Optional[dict] = None
    ) -> tuple[TaskCapability, float]:
        """
        Classify with confidence score (0.0 to 1.0).
        Higher confidence = stronger keyword match.
        
        Returns:
            (task_type, confidence_score)
        """
        query_lower = query.lower()
        
        # Count keyword matches for each category
        scores = {
            TaskCapability.CODE: self._count_matches(query_lower, self.code_keywords),
            TaskCapability.RAG: self._count_matches(query_lower, self.rag_keywords),
            TaskCapability.SUMMARIZATION: self._count_matches(query_lower, self.summarization_keywords),
            TaskCapability.REASONING: self._count_matches(query_lower, self.reasoning_keywords),
        }
        
        # Boost RAG if context present
        if context and context.get('has_retrieved_docs'):
            scores[TaskCapability.RAG] += 5
        
        # Find highest score
        if max(scores.values()) > 0:
            task_type = max(scores, key=scores.get)
            # Normalize confidence (cap at 1.0)
            confidence = min(1.0, scores[task_type] / 3.0)
        else:
            task_type = TaskCapability.CHAT
            confidence = 0.5  # Medium confidence for default
        
        logger.info(
            "Task classified with confidence",
            task=task_type.value,
            confidence=round(confidence, 2),
            query_preview=query[:50]
        )
        
        return task_type, confidence
    
    def _count_matches(self, text: str, keywords: list[str]) -> int:
        """Count how many keywords match in the text."""
        count = 0
        for keyword in keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text):
                count += 1
        return count


# Global classifier instance
classifier = TaskClassifier()