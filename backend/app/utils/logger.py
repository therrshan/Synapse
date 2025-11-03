import structlog
import logging
import sys
from typing import Any
from app.config import settings


def setup_logging() -> structlog.BoundLogger:
    """
    Configure structured logging for Synapse.
    Returns JSON logs for production monitoring.
    """
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.dev.set_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer() if settings.environment == "production"
            else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, settings.log_level.upper())
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    return structlog.get_logger("synapse")


# Global logger instance
logger = setup_logging()


def log_model_request(
    model_name: str,
    task_type: str,
    prompt_length: int,
    **kwargs: Any
) -> None:
    """Log model request for monitoring."""
    logger.info(
        "model_request",
        model=model_name,
        task_type=task_type,
        prompt_length=prompt_length,
        **kwargs
    )


def log_model_response(
    model_name: str,
    task_type: str,
    response_length: int,
    latency_ms: float,
    success: bool,
    **kwargs: Any
) -> None:
    """Log model response with performance metrics."""
    logger.info(
        "model_response",
        model=model_name,
        task_type=task_type,
        response_length=response_length,
        latency_ms=latency_ms,
        success=success,
        **kwargs
    )


def log_routing_decision(
    task_type: str,
    selected_model: str,
    reasoning: str,
    **kwargs: Any
) -> None:
    """Log orchestrator routing decisions."""
    logger.info(
        "routing_decision",
        task_type=task_type,
        selected_model=selected_model,
        reasoning=reasoning,
        **kwargs
    )