import time
from typing import Optional
from openai import AsyncOpenAI
from app.models.base import BaseModelAdapter, ModelResponse, ModelConfig
from app.utils.logger import logger


class OpenAIAdapter(BaseModelAdapter):
    """
    Adapter for OpenAI API models (GPT-4o-mini, GPT-3.5-turbo, etc.)
    """
    
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        
        if not config.api_key:
            raise ValueError(f"OpenAI API key required for {config.name}")
        
        self.client = AsyncOpenAI(
            api_key=config.api_key,
            timeout=config.timeout_seconds
        )
        
        logger.info(f"Initialized OpenAI adapter", model=self.name)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Generate response using OpenAI API.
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
                "OpenAI generation complete",
                model=self.name,
                latency_ms=round(latency_ms, 2),
                tokens=usage.total_tokens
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
                    "cost_estimate": self.get_cost_estimate(usage.total_tokens)
                }
            )
            
        except Exception as e:
            logger.error(
                "OpenAI generation failed",
                model=self.name,
                error=str(e)
            )
            raise Exception(f"OpenAI request failed for {self.name}: {str(e)}")
    
    async def health_check(self) -> bool:
        """Check if OpenAI API is accessible."""
        try:
            # Make a minimal request to verify API key works
            await self.client.models.list()
            return True
        except Exception as e:
            logger.warning(f"OpenAI health check failed", model=self.name, error=str(e))
            return False