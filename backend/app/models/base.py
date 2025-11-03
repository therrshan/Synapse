from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum


class ModelType(str, Enum):
    """Types of model backends."""
    VLLM = "vllm"
    OPENAI = "openai"
    GROQ = "groq"
    ANTHROPIC = "anthropic"


class TaskCapability(str, Enum):
    """Task types models can handle."""
    CHAT = "chat"
    CODE = "code"
    REASONING = "reasoning"
    SUMMARIZATION = "summarization"
    RAG = "rag"


@dataclass
class ModelConfig:
    """Configuration for a model."""
    name: str
    model_type: ModelType
    model_id: str  # e.g., "gpt-4o-mini", "llama-3.1-8b"
    capabilities: List[TaskCapability]
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    
    # Performance characteristics
    avg_latency_ms: float = 1000.0
    cost_per_1k_tokens: float = 0.0  # $0 for local models
    max_context_length: int = 8192
    
    # Model parameters
    default_temperature: float = 0.7
    max_tokens: int = 2048
    timeout_seconds: int = 60


@dataclass
class ModelResponse:
    """Standardized response from any model."""
    model_name: str
    content: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: float
    finish_reason: str
    metadata: Dict[str, Any]


class BaseModelAdapter(ABC):
    """
    Abstract base class for all model adapters.
    All model integrations (vLLM, OpenAI, Groq) inherit from this.
    """
    
    def __init__(self, config: ModelConfig):
        self.config = config
        self.name = config.name
        self.capabilities = config.capabilities
    
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Generate a response from the model.
        
        Args:
            prompt: User input/prompt
            system_prompt: System instructions (optional)
            temperature: Sampling temperature (optional, uses default if None)
            max_tokens: Max tokens to generate (optional)
            **kwargs: Additional model-specific parameters
            
        Returns:
            ModelResponse with standardized output
        """
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the model is available and responding.
        
        Returns:
            True if model is healthy, False otherwise
        """
        pass
    
    def supports_task(self, task_type: TaskCapability) -> bool:
        """Check if this model can handle a specific task type."""
        return task_type in self.capabilities
    
    def get_cost_estimate(self, total_tokens: int) -> float:
        """Estimate cost for a given number of tokens."""
        return (total_tokens / 1000.0) * self.config.cost_per_1k_tokens
    
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(name={self.name}, "
            f"type={self.config.model_type}, "
            f"capabilities={self.capabilities})"
        )