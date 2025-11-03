from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class ChatRequest(BaseModel):
    """Request for single chat completion."""
    query: str = Field(..., description="User's query/prompt", min_length=1)
    system_prompt: Optional[str] = Field(None, description="System instructions")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, ge=1, le=4096, description="Maximum tokens to generate")
    
    # Routing controls
    force_model: Optional[str] = Field(None, description="Force specific model by name")
    force_task_type: Optional[str] = Field(None, description="Override task classification")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Write a Python function to calculate prime numbers",
                "temperature": 0.7,
                "max_tokens": 500
            }
        }


class MultiModelRequest(BaseModel):
    """Request for multi-model comparison."""
    query: str = Field(..., description="User's query/prompt", min_length=1)
    num_models: int = Field(2, ge=1, le=5, description="Number of models to compare")
    system_prompt: Optional[str] = Field(None, description="System instructions")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=4096)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Explain quantum computing in simple terms",
                "num_models": 3,
                "max_tokens": 200
            }
        }


class StrategyUpdateRequest(BaseModel):
    """Request to change routing strategy."""
    strategy: str = Field(
        ...,
        description="New routing strategy",
        pattern="^(cost_optimized|speed_optimized|quality_optimized|balanced|round_robin)$"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "strategy": "cost_optimized"
            }
        }