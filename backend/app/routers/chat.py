from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from app.schemas.requests import ChatRequest, MultiModelRequest
from app.schemas.responses import ChatResponse, MultiModelResponse
from app.core.orchestrator import orchestrator, OrchestrationRequest
from app.models.base import TaskCapability
from app.context.session import session_manager
from app.utils.logger import logger

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat_completion(
    request: ChatRequest,
    x_session_id: Optional[str] = Header(None)
):
    """
    Generate a chat completion using intelligent model routing.
    
    Supports multi-turn conversations via session management.
    Pass session ID in X-Session-ID header to maintain context.
    """
    try:
        # Create or use existing session
        session_id = x_session_id or session_manager.create_session()
        
        # Add user message to history
        session_manager.add_user_message(session_id, request.query)
        
        # Get conversation context (last 10 messages)
        context_history = session_manager.get_conversation_context(session_id, max_messages=10)
        
        # Build system prompt with conversation history
        system_prompt = request.system_prompt or ""
        if context_history:
            system_prompt = f"""Previous conversation:
{context_history}

Now respond to the user's latest message, taking into account the conversation history above."""
        
        # Build enhanced context
        enhanced_context = request.context or {}
        if context_history:
            enhanced_context['has_conversation_history'] = True
        
        # Convert request to orchestration request
        orch_request = OrchestrationRequest(
            query=request.query,
            system_prompt=system_prompt if system_prompt else None,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            context=enhanced_context,
            force_model=request.force_model,
            force_task_type=TaskCapability(request.force_task_type) if request.force_task_type else None
        )
        
        # Process through orchestrator
        response = await orchestrator.process(orch_request)
        
        # Add assistant response to history
        session_manager.add_assistant_message(
            session_id=session_id,
            content=response.response,
            model_used=response.model_used,
            tokens_used=response.tokens_used,
            latency_ms=response.latency_ms,
            metadata=response.metadata
        )
        
        # Convert to API response
        api_response = ChatResponse(
            query=response.query,
            response=response.response,
            model_used=response.model_used,
            task_type=response.task_type,
            latency_ms=response.latency_ms,
            tokens_used=response.tokens_used,
            cost_estimate=response.cost_estimate,
            metadata={
                **response.metadata,
                "session_id": session_id
            }
        )
        
        return api_response
        
    except ValueError as e:
        logger.error("Invalid request", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Chat completion failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/compare", response_model=MultiModelResponse)
async def compare_models(request: MultiModelRequest):
    """
    Compare responses from multiple models for the same query.
    
    Useful for:
    - A/B testing different models
    - Evaluating response quality
    - Demonstrating model differences
    """
    try:
        # Convert to orchestration request
        orch_request = OrchestrationRequest(
            query=request.query,
            system_prompt=request.system_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        # Get responses from multiple models
        responses = await orchestrator.process_multi_model(
            orch_request,
            num_models=request.num_models
        )
        
        # Convert to API responses
        chat_responses = [
            ChatResponse(
                query=r.query,
                response=r.response,
                model_used=r.model_used,
                task_type=r.task_type,
                latency_ms=r.latency_ms,
                tokens_used=r.tokens_used,
                cost_estimate=r.cost_estimate,
                metadata=r.metadata
            )
            for r in responses
        ]
        
        # Calculate totals
        total_latency = max(r.latency_ms for r in responses)  # Parallel execution
        total_tokens = sum(r.tokens_used for r in responses)
        total_cost = sum(r.cost_estimate for r in responses)
        
        return MultiModelResponse(
            query=request.query,
            responses=chat_responses,
            total_latency_ms=total_latency,
            total_tokens=total_tokens,
            total_cost=total_cost
        )
        
    except Exception as e:
        logger.error("Multi-model comparison failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get("/session/{session_id}")
async def get_session_info(session_id: str):
    """Get session information and statistics."""
    try:
        info = session_manager.get_session_info(session_id)
        return info
    except Exception as e:
        logger.error("Failed to get session info", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear session history."""
    try:
        success = session_manager.clear_session(session_id)
        if success:
            return {"message": "Session cleared", "session_id": session_id}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    except Exception as e:
        logger.error("Failed to clear session", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))