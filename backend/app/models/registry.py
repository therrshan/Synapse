from typing import Dict, List, Optional
import httpx
from app.models.base import (
    BaseModelAdapter,
    ModelConfig,
    ModelType,
    TaskCapability
)
from app.models.vllm_adapter import VLLMAdapter
from app.models.openai_adapter import OpenAIAdapter
from app.models.groq_adapter import GroqAdapter
from app.config import settings
from app.utils.logger import logger


class ModelRegistry:
    """
    Central registry for all available models.
    Manages model lifecycle, health checks, and lookups.
    """
    
    def __init__(self):
        self.models: Dict[str, BaseModelAdapter] = {}
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all configured models."""
        
        # Local vLLM Models (check if servers are running)
        self._register_vllm_models()
        
        # API Models
        self._register_openai_models()
        self._register_groq_models()
        
        logger.info(
            "Model registry initialized",
            total_models=len(self.models),
            models=list(self.models.keys())
        )
    
    def _check_vllm_server(self, url: str) -> bool:
        """Check if vLLM server is running at the given URL."""
        try:
            # Quick synchronous check during initialization
            response = httpx.get(f"{url}/models", timeout=2.0)
            return response.status_code == 200
        except Exception:
            return False
    
    def _register_vllm_models(self):
        """Register local vLLM-served models (only if servers are running)."""
        
        # Check LLaMA server
        llama_available = self._check_vllm_server(settings.vllm_llama_url)
        if llama_available:
            llama_config = ModelConfig(
                name="llama-3.1-8b",
                model_type=ModelType.VLLM,
                model_id="meta-llama/Llama-3.1-8B-Instruct",
                base_url=settings.vllm_llama_url,
                capabilities=[
                    TaskCapability.CHAT,
                    TaskCapability.REASONING,
                    TaskCapability.SUMMARIZATION,
                    TaskCapability.RAG
                ],
                avg_latency_ms=500.0,
                cost_per_1k_tokens=0.0,
                max_context_length=8192
            )
            self._register_model(VLLMAdapter(llama_config))
        else:
            logger.warning(
                "LLaMA vLLM server not available",
                url=settings.vllm_llama_url,
                tip="Start with: vllm serve meta-llama/Llama-3.1-8B-Instruct --port 8000"
            )
        
        # Check CodeLLaMA server
        code_available = self._check_vllm_server(settings.vllm_code_url)
        if code_available:
            code_config = ModelConfig(
                name="codellama-7b",
                model_type=ModelType.VLLM,
                model_id="codellama/CodeLlama-7b-Instruct-hf",
                base_url=settings.vllm_code_url,
                capabilities=[
                    TaskCapability.CODE,
                ],
                avg_latency_ms=450.0,
                cost_per_1k_tokens=0.0,
                max_context_length=16384
            )
            self._register_model(VLLMAdapter(code_config))
        else:
            logger.warning(
                "CodeLLaMA vLLM server not available",
                url=settings.vllm_code_url,
                tip="Start with: vllm serve codellama/CodeLlama-7b-Instruct-hf --port 8001"
            )
    
    def _register_openai_models(self):
        """Register OpenAI API models."""
        
        if not settings.openai_api_key:
            logger.warning("OpenAI API key not found, skipping OpenAI models")
            return
        
        # GPT-4o-mini - Fast and cheap
        gpt_config = ModelConfig(
            name="gpt-4o-mini",
            model_type=ModelType.OPENAI,
            model_id="gpt-4o-mini",
            api_key=settings.openai_api_key,
            capabilities=[
                TaskCapability.CHAT,
                TaskCapability.REASONING,
                TaskCapability.CODE,
                TaskCapability.SUMMARIZATION,
                TaskCapability.RAG
            ],
            avg_latency_ms=1500.0,
            cost_per_1k_tokens=0.00015,
            max_context_length=128000
        )
        self._register_model(OpenAIAdapter(gpt_config))
    
    def _register_groq_models(self):
        """Register Groq API models."""
        
        if not settings.groq_api_key:
            logger.warning("Groq API key not found, skipping Groq models")
            return
        
        # LLaMA 3.3 70B via Groq - Fast inference
        groq_config = ModelConfig(
            name="llama3.3-70b",
            model_type=ModelType.GROQ,
            model_id="llama-3.3-70b-versatile",
            api_key=settings.groq_api_key,
            capabilities=[
                TaskCapability.CHAT,
                TaskCapability.REASONING,
                TaskCapability.CODE,  # Added CODE capability
                TaskCapability.SUMMARIZATION,
                TaskCapability.RAG
            ],
            avg_latency_ms=800.0,
            cost_per_1k_tokens=0.0,
            max_context_length=8192
        )
        self._register_model(GroqAdapter(groq_config))

        # LLaMA 3.1 8B via Groq - Ultra-fast, smaller model
        groq_llama_8b_config = ModelConfig(
            name="llama3.1-8b",
            model_type=ModelType.GROQ,
            model_id="llama-3.1-8b-instant",
            api_key=settings.groq_api_key,
            capabilities=[
                TaskCapability.CHAT,
                TaskCapability.SUMMARIZATION,
                TaskCapability.RAG
            ],
            avg_latency_ms=400.0,  # Super fast!
            cost_per_1k_tokens=0.0,
            max_context_length=8192
        )
        self._register_model(GroqAdapter(groq_llama_8b_config))
    
    def _register_model(self, adapter: BaseModelAdapter):
        """Add a model to the registry."""
        self.models[adapter.name] = adapter
        logger.info(
            "Model registered",
            name=adapter.name,
            type=adapter.config.model_type,
            capabilities=adapter.capabilities
        )
    
    def get_model(self, name: str) -> Optional[BaseModelAdapter]:
        """Get a model by name."""
        return self.models.get(name)
    
    def get_models_by_capability(
        self, 
        capability: TaskCapability
    ) -> List[BaseModelAdapter]:
        """Get all models that support a specific task."""
        return [
            model for model in self.models.values()
            if model.supports_task(capability)
        ]
    
    def get_all_models(self) -> List[BaseModelAdapter]:
        """Get all registered models."""
        return list(self.models.values())
    
    async def health_check_all(self) -> Dict[str, bool]:
        """Check health of all models."""
        results = {}
        for name, model in self.models.items():
            try:
                is_healthy = await model.health_check()
                results[name] = is_healthy
                
                status = "✅ healthy" if is_healthy else "❌ unhealthy"
                logger.info(f"Health check: {name} is {status}")
            except Exception as e:
                results[name] = False
                logger.error(f"Health check failed for {name}", error=str(e))
        
        return results
    
    def get_cheapest_model(
        self, 
        capability: TaskCapability
    ) -> Optional[BaseModelAdapter]:
        """Get the cheapest model for a given task."""
        candidates = self.get_models_by_capability(capability)
        if not candidates:
            return None
        
        return min(candidates, key=lambda m: m.config.cost_per_1k_tokens)
    
    def get_fastest_model(
        self, 
        capability: TaskCapability
    ) -> Optional[BaseModelAdapter]:
        """Get the fastest model for a given task."""
        candidates = self.get_models_by_capability(capability)
        if not candidates:
            return None
        
        return min(candidates, key=lambda m: m.config.avg_latency_ms)


# Global registry instance
registry = ModelRegistry()