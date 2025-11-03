import httpx
import time
from typing import Optional, Dict, Any
from app.models.base import BaseModelAdapter, ModelResponse, ModelConfig
from app.utils.logger import logger


class VLLMAdapter(BaseModelAdapter):
    """
    Adapter for vLLM-served local models (LLaMA, CodeLLaMA).
    Communicates with vLLM's OpenAI-compatible API.
    """
    
    def __init__(self, config: ModelConfig):
        super().__init__(config)
        self.client = httpx.AsyncClient(
            base_url=config.base_url,
            timeout=config.timeout_seconds
        )
        logger.info(f"Initialized vLLM adapter", model=self.name, url=config.base_url)
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Generate response using vLLM server.
        Uses OpenAI-compatible /v1/completions or /v1/chat/completions endpoint.
        """
        start_time = time.time()
        
        # Build request payload
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.config.model_id,
            "messages": messages,
            "temperature": temperature or self.config.default_temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
            **kwargs
        }
        
        try:
            response = await self.client.post(
                "/chat/completions",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract response data
            choice = data["choices"][0]
            content = choice["message"]["content"]
            usage = data.get("usage", {})
            
            latency_ms = (time.time() - start_time) * 1000
            
            logger.info(
                "vLLM generation complete",
                model=self.name,
                latency_ms=round(latency_ms, 2),
                tokens=usage.get("total_tokens", 0)
            )
            
            return ModelResponse(
                model_name=self.name,
                content=content,
                prompt_tokens=usage.get("prompt_tokens", 0),
                completion_tokens=usage.get("completion_tokens", 0),
                total_tokens=usage.get("total_tokens", 0),
                latency_ms=latency_ms,
                finish_reason=choice.get("finish_reason", "stop"),
                metadata={
                    "model_id": self.config.model_id,
                    "temperature": payload["temperature"],
                }
            )
            
        except httpx.HTTPError as e:
            logger.error(
                "vLLM generation failed",
                model=self.name,
                error=str(e)
            )
            raise Exception(f"vLLM request failed for {self.name}: {str(e)}")
    
    async def health_check(self) -> bool:
        """Check if vLLM server is responding."""
        try:
            response = await self.client.get("/models")
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"vLLM health check failed", model=self.name, error=str(e))
            return False
    
    async def close(self):
        """Clean up HTTP client."""
        await self.client.aclose()