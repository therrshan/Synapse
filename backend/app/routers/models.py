from fastapi import APIRouter, HTTPException
from app.schemas.requests import StrategyUpdateRequest
from app.schemas.responses import ModelsListResponse, ModelInfo, HealthCheckResponse, StrategyResponse
from app.models.registry import registry
from app.core.orchestrator import orchestrator
from app.core.model_selector import RoutingStrategy
from app.utils.logger import logger
from app.utils.metrics import metrics_tracker

router = APIRouter(prefix="/models", tags=["Models"])


@router.get("/", response_model=ModelsListResponse)
async def list_models():
    """
    Get list of all registered models with their capabilities and metadata.
    """
    models = registry.get_all_models()
    
    model_infos = [
        ModelInfo(
            name=model.name,
            model_type=model.config.model_type.value,
            model_id=model.config.model_id,
            capabilities=[cap.value for cap in model.capabilities],
            avg_latency_ms=model.config.avg_latency_ms,
            cost_per_1k_tokens=model.config.cost_per_1k_tokens,
            max_context_length=model.config.max_context_length
        )
        for model in models
    ]
    
    return ModelsListResponse(
        models=model_infos,
        total_count=len(model_infos)
    )


@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Check health status of all registered models.
    """
    try:
        health_results = await registry.health_check_all()
        healthy_count = sum(1 for is_healthy in health_results.values() if is_healthy)
        total_count = len(health_results)
        
        # Determine overall status
        if healthy_count == total_count:
            status = "healthy"
        elif healthy_count > 0:
            status = "degraded"
        else:
            status = "unhealthy"
        
        return HealthCheckResponse(
            status=status,
            models=health_results,
            healthy_count=healthy_count,
            total_count=total_count
        )
        
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Health check error: {str(e)}")


@router.get("/strategy", response_model=StrategyResponse)
async def get_strategy():
    """
    Get current routing strategy.
    """
    current_strategy = orchestrator.selector.strategy.value
    
    return StrategyResponse(
        strategy=current_strategy,
        message=f"Current routing strategy is '{current_strategy}'"
    )


@router.post("/strategy", response_model=StrategyResponse)
async def update_strategy(request: StrategyUpdateRequest):
    """
    Update the routing strategy.
    
    Available strategies:
    - cost_optimized: Always use cheapest model
    - speed_optimized: Always use fastest model
    - quality_optimized: Use best model for task
    - balanced: Smart routing based on task complexity (default)
    - round_robin: Distribute load evenly
    """
    try:
        strategy = RoutingStrategy(request.strategy)
        orchestrator.set_routing_strategy(strategy)
        
        return StrategyResponse(
            strategy=strategy.value,
            message=f"Routing strategy updated to '{strategy.value}'"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid strategy: {str(e)}")

@router.get("/metrics/summary")
async def get_metrics_summary():
    """Get aggregated metrics summary."""
    try:
        stats = metrics_tracker.get_summary_stats()
        return stats
    except Exception as e:
        logger.error("Failed to get metrics summary", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/timeseries")
async def get_metrics_timeseries(hours: int = 24, interval_minutes: int = 60):
    """Get time-series metrics for charts."""
    try:
        data = metrics_tracker.get_timeseries_data(hours=hours, interval_minutes=interval_minutes)
        return data
    except Exception as e:
        logger.error("Failed to get timeseries data", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))