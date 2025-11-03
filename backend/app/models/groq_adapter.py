import time
from typing import Optional
from groq import AsyncGroq
from app.models.base import BaseModelAdapter, ModelResponse, ModelConfig
from app.utils.logger import logger


class GroqAdapter(BaseModelAdapter):
    """
    Adapter for Groq API models (ultra-fast inference).
    Supports LLaMA 3.1 70B, Mixtral, and other models via Groq's infrastructure.
    """
    
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        
        if not config.api_key:
            raise ValueError(f"Groq API key required for {config.name}")
        
        self.client = AsyncGroq(
            api_key=config.api_key,
            timeout=config.timeout_seconds
        )
        
        logger.info(f"Initialized Groq adapter", model=self.name)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Generate response using Groq API.
        Groq is known for extremely fast inference times.
        """
        start_time = time.time()
        
        # Build messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = await self.client.chat.completions.create(
                model=self.config.model_id,
                messages=messages,
                temperature=temperature or self.config.default_temperature,
                max_tokens=max_tokens or self.config.max_tokens,
                **kwargs
            )
            
            # Extract response data
            choice = response.choices[0]
            content = choice.message.content
            usage = response.usage
            
            latency_ms = (time.time() - start_time) * 1000
            
            logger.info(
                "Groq generation complete",
                model=self.name,
                latency_ms=round(latency_ms, 2),
                tokens=usage.total_tokens,
                note="⚡ Ultra-fast inference"
            )
            
            return ModelResponse(
                model_name=self.name,
                content=content,
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                latency_ms=latency_ms,
                finish_reason=choice.finish_reason,
                metadata={
                    "model_id": self.config.model_id,
                    "temperature": temperature or self.config.default_temperature,
                    "provider": "groq",
                    "speed_tier": "ultra-fast"
                }
            )
            
        except Exception as e:
            logger.error(
                "Groq generation failed",
                model=self.name,
                error=str(e)
            )
            raise Exception(f"Groq request failed for {self.name}: {str(e)}")
    
    async def health_check(self) -> bool:
        """Check if Groq API is accessible."""
        try:
            # Groq doesn't have a models.list endpoint yet, so we do a minimal request
            response = await self.generate(
                prompt="test",
                max_tokens=1
            )
            return True
        except Exception as e:
            logger.warning(f"Groq health check failed", model=self.name, error=str(e))
            return False