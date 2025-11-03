from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    
    # API Keys
    openai_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    
    # Local vLLM Servers
    vllm_llama_url: str = "http://localhost:8000/v1"
    vllm_code_url: str = "http://localhost:8001/v1"
    
    # Redis Configuration
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Qdrant Vector DB
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "knowledge_base"
    
    # Embedding Configuration
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    
    # Application Settings
    app_name: str = "Synapse"
    app_version: str = "0.1.0"
    log_level: str = "INFO"
    environment: str = "development"
    
    # Model Configuration
    default_temperature: float = 0.7
    max_tokens: int = 2048
    timeout_seconds: int = 60
    
    # RAG Settings
    top_k_results: int = 5
    similarity_threshold: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses lru_cache to ensure we only load settings once.
    """
    return Settings()


# Convenience function to get settings
settings = get_settings()