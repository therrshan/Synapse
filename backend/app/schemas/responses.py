from pydantic import BaseModel, Field
from typing import Dict, Any, List


class ChatResponse(BaseModel):
    """Response from single chat completion."""
    query: str = Field(..., description="Original user query")
    response: str = Field(..., description="Model's response")
    model_used: str = Field(..., description="Name of model that generated response")
    task_type: str = Field(..., description="Classified task type")
    latency_ms: float = Field(..., description="Response latency in milliseconds")
    tokens_used: int = Field(..., description="Total tokens consumed")
    cost_estimate: float = Field(..., description="Estimated cost in USD")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class MultiModelResponse(BaseModel):
    """Response from multi-model comparison."""
    query: str
    responses: List[ChatResponse]
    total_latency_ms: float
    total_tokens: int
    total_cost: float


class ModelInfo(BaseModel):
    """Information about a registered model."""
    name: str
    model_type: str
    model_id: str
    capabilities: List[str]
    avg_latency_ms: float
    cost_per_1k_tokens: float
    max_context_length: int


class ModelsListResponse(BaseModel):
    """List of all available models."""
    models: List[ModelInfo]
    total_count: int


class HealthCheckResponse(BaseModel):
    """Health check results for all models."""
    status: str = Field(..., description="Overall status: healthy/degraded/unhealthy")
    models: Dict[str, bool] = Field(..., description="Per-model health status")
    healthy_count: int
    total_count: int


class StrategyResponse(BaseModel):
    """Current routing strategy."""
    strategy: str = Field(..., description="Current routing strategy")
    message: str = Field(..., description="Status message")