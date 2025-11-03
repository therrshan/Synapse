from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.core.task_classifier import classifier
from app.core.model_selector import selector, RoutingStrategy
from app.models.base import ModelResponse, TaskCapability
from app.utils.logger import logger, log_model_request, log_model_response
from app.utils.metrics import metrics_tracker


@dataclass
class OrchestrationRequest:
    """Request to the orchestrator."""
    query: str
    system_prompt: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    context: Optional[Dict[str, Any]] = None
    
    # Routing overrides (optional)
    force_model: Optional[str] = None  # Force specific model
    force_task_type: Optional[TaskCapability] = None  # Override classification


@dataclass
class OrchestrationResponse:
    """Response from the orchestrator."""
    query: str
    response: str
    model_used: str
    task_type: str
    latency_ms: float
    tokens_used: int
    cost_estimate: float
    metadata: Dict[str, Any]


class Orchestrator:
    """
    Main orchestration engine.
    Coordinates task classification, model selection, and execution.
    """
    
    def __init__(self):
        self.classifier = classifier
        self.selector = selector
        logger.info("Orchestrator initialized", strategy=selector.strategy.value)
    
    async def process(self, request: OrchestrationRequest) -> OrchestrationResponse:
        """
        Process a user request through the orchestration pipeline.
        
        Pipeline:
        1. Classify task type
        2. Select best model
        3. Execute generation
        4. Return standardized response
        """
        logger.info("Processing orchestration request", query_preview=request.query[:50])
        
        # Step 1: Classify task type
        if request.force_task_type:
            task_type = request.force_task_type
            logger.info("Task type forced", task_type=task_type.value)
        else:
            task_type = self.classifier.classify(request.query, request.context)
        
        # Step 2: Select model
        if request.force_model:
            from app.models.registry import registry
            model = registry.get_model(request.force_model)
            if not model:
                raise ValueError(f"Forced model '{request.force_model}' not found")
            logger.info("Model selection forced", model=request.force_model)
        else:
            model = self.selector.select_model(task_type, request.context)
            if not model:
                raise ValueError(f"No suitable model found for task: {task_type.value}")
        
        # Step 3: Execute generation
        log_model_request(
            model_name=model.name,
            task_type=task_type.value,
            prompt_length=len(request.query)
        )
        
        try:
            response = await model.generate(
                prompt=request.query,
                system_prompt=request.system_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens
            )
            
            log_model_response(
                model_name=model.name,
                task_type=task_type.value,
                response_length=len(response.content),
                latency_ms=response.latency_ms,
                success=True,
                tokens=response.total_tokens
            )
            
            # Track metrics
            metrics_tracker.record_request(
                model_name=model.name,
                task_type=task_type.value,
                latency_ms=response.latency_ms,
                tokens_used=response.total_tokens,
                cost=model.get_cost_estimate(response.total_tokens),
                success=True
            )
            
            # Step 4: Build orchestration response
            return OrchestrationResponse(
                query=request.query,
                response=response.content,
                model_used=model.name,
                task_type=task_type.value,
                latency_ms=response.latency_ms,
                tokens_used=response.total_tokens,
                cost_estimate=model.get_cost_estimate(response.total_tokens),
                metadata={
                    "model_type": model.config.model_type.value,
                    "finish_reason": response.finish_reason,
                    "prompt_tokens": response.prompt_tokens,
                    "completion_tokens": response.completion_tokens,
                    **response.metadata
                }
            )
            
        except Exception as e:
            log_model_response(
                model_name=model.name,
                task_type=task_type.value,
                response_length=0,
                latency_ms=0,
                success=False,
                error=str(e)
            )
            raise
    
    async def process_multi_model(
        self,
        request: OrchestrationRequest,
        num_models: int = 2
    ) -> list[OrchestrationResponse]:
        """
        Process the same request with multiple models for comparison.
        Useful for A/B testing or getting diverse responses.
        """
        logger.info(
            "Processing multi-model request",
            query_preview=request.query[:50],
            num_models=num_models
        )
        
        # Classify task
        task_type = request.force_task_type or self.classifier.classify(
            request.query,
            request.context
        )
        
        # Get multiple models
        from app.models.registry import registry
        candidates = registry.get_models_by_capability(task_type)
        
        if len(candidates) < num_models:
            logger.warning(
                f"Only {len(candidates)} models available for {task_type.value}, "
                f"requested {num_models}"
            )
            num_models = len(candidates)
        
        # Generate responses from multiple models
        responses = []
        for i in range(num_models):
            model = candidates[i]
            
            # Create individual request
            model_request = OrchestrationRequest(
                query=request.query,
                system_prompt=request.system_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                context=request.context,
                force_model=model.name
            )
            
            response = await self.process(model_request)
            responses.append(response)
        
        return responses
    
    def set_routing_strategy(self, strategy: RoutingStrategy):
        """Change the routing strategy."""
        self.selector.set_strategy(strategy)
        logger.info("Orchestrator strategy updated", new_strategy=strategy.value)


# Global orchestrator instance
orchestrator = Orchestrator()