from typing import Optional, List
from enum import Enum
from app.models.base import BaseModelAdapter, TaskCapability
from app.models.registry import registry
from app.utils.logger import logger, log_routing_decision


class RoutingStrategy(str, Enum):
    """Strategies for selecting models."""
    COST_OPTIMIZED = "cost_optimized"      # Always use cheapest
    SPEED_OPTIMIZED = "speed_optimized"    # Always use fastest
    QUALITY_OPTIMIZED = "quality_optimized"  # Use best model
    BALANCED = "balanced"                  # Balance cost/speed/quality
    ROUND_ROBIN = "round_robin"            # Distribute load evenly


class ModelSelector:
    """
    Selects the best model for a given task based on routing strategy.
    """
    
    def __init__(self, strategy: RoutingStrategy = RoutingStrategy.BALANCED):
        self.strategy = strategy
        self._round_robin_index = {}  # Track RR state per task type
    
    def select_model(
        self,
        task_type: TaskCapability,
        context: Optional[dict] = None
    ) -> Optional[BaseModelAdapter]:
        """
        Select the best model for a given task.
        
        Args:
            task_type: Type of task to perform
            context: Optional context (budget, latency requirements, etc.)
            
        Returns:
            Selected model adapter or None if no suitable model found
        """
        # Get all models that can handle this task
        candidates = registry.get_models_by_capability(task_type)
        
        if not candidates:
            logger.warning(f"No models available for task: {task_type.value}")
            return None
        
        # Apply routing strategy
        if self.strategy == RoutingStrategy.COST_OPTIMIZED:
            selected = self._select_cheapest(candidates)
            reasoning = "Minimizing cost"
            
        elif self.strategy == RoutingStrategy.SPEED_OPTIMIZED:
            selected = self._select_fastest(candidates)
            reasoning = "Minimizing latency"
            
        elif self.strategy == RoutingStrategy.QUALITY_OPTIMIZED:
            selected = self._select_best_quality(candidates, task_type)
            reasoning = "Maximizing quality"
            
        elif self.strategy == RoutingStrategy.BALANCED:
            selected = self._select_balanced(candidates, task_type, context)
            reasoning = "Balancing cost/speed/quality"
            
        elif self.strategy == RoutingStrategy.ROUND_ROBIN:
            selected = self._select_round_robin(candidates, task_type)
            reasoning = "Load distribution"
            
        else:
            selected = candidates[0]
            reasoning = "Default selection"
        
        if selected:
            log_routing_decision(
                task_type=task_type.value,
                selected_model=selected.name,
                reasoning=reasoning
            )
        
        return selected
    
    def _select_cheapest(self, candidates: List[BaseModelAdapter]) -> BaseModelAdapter:
        """Select the cheapest model."""
        return min(candidates, key=lambda m: m.config.cost_per_1k_tokens)
    
    def _select_fastest(self, candidates: List[BaseModelAdapter]) -> BaseModelAdapter:
        """Select the fastest model."""
        return min(candidates, key=lambda m: m.config.avg_latency_ms)
    
    def _select_best_quality(
        self,
        candidates: List[BaseModelAdapter],
        task_type: TaskCapability
    ) -> BaseModelAdapter:
        """
        Select highest quality model.
        Quality heuristic: larger models > API models > local models
        """
        # Prefer specific models for specific tasks
        if task_type == TaskCapability.CODE:
            # CodeLLaMA is specialized for code
            code_model = next((m for m in candidates if 'code' in m.name.lower()), None)
            if code_model:
                return code_model
        
        if task_type == TaskCapability.REASONING:
            # Prefer larger models for reasoning
            groq_model = next((m for m in candidates if 'groq' in m.name.lower()), None)
            if groq_model:
                return groq_model
        
        # Default: prefer API models over local
        api_models = [m for m in candidates if m.config.model_type.value in ['openai', 'groq']]
        if api_models:
            return api_models[0]
        
        return candidates[0]
    
    def _select_balanced(
        self,
        candidates: List[BaseModelAdapter],
        task_type: TaskCapability,
        context: Optional[dict] = None
    ) -> BaseModelAdapter:
        """
        Balanced selection based on task complexity and requirements.
        
        Logic:
        - Simple tasks → local models (fast, free)
        - Complex tasks → API models (higher quality)
        - Code tasks → CodeLLaMA if available
        """
        # Check if user specified preference
        if context:
            if context.get('prefer_speed'):
                return self._select_fastest(candidates)
            if context.get('prefer_cost'):
                return self._select_cheapest(candidates)
        
        # Task-specific routing
        if task_type == TaskCapability.CODE:
            # Use CodeLLaMA for code tasks
            code_model = next((m for m in candidates if 'code' in m.name.lower()), None)
            if code_model:
                return code_model
        
        if task_type == TaskCapability.CHAT:
            # Use fast local model for simple chat
            local_models = [m for m in candidates if m.config.cost_per_1k_tokens == 0.0]
            if local_models:
                return self._select_fastest(local_models)
        
        if task_type == TaskCapability.REASONING:
            # Use powerful model for reasoning
            groq_model = next((m for m in candidates if 'groq' in m.name.lower()), None)
            if groq_model:
                return groq_model
        
        # Default: cheapest model
        return self._select_cheapest(candidates)
    
    def _select_round_robin(
        self,
        candidates: List[BaseModelAdapter],
        task_type: TaskCapability
    ) -> BaseModelAdapter:
        """Distribute requests evenly across models."""
        task_key = task_type.value
        
        # Initialize index for this task type if needed
        if task_key not in self._round_robin_index:
            self._round_robin_index[task_key] = 0
        
        # Get current model
        idx = self._round_robin_index[task_key]
        selected = candidates[idx % len(candidates)]
        
        # Increment for next time
        self._round_robin_index[task_key] += 1
        
        return selected
    
    def set_strategy(self, strategy: RoutingStrategy):
        """Change routing strategy."""
        self.strategy = strategy
        logger.info(f"Routing strategy changed to: {strategy.value}")


# Global selector instance (can be reconfigured)
selector = ModelSelector(strategy=RoutingStrategy.BALANCED)