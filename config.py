"""Configuration management for the enterprise chatbot."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Gemini Configuration
    gemini_api_key: str = "demo-key"
    gemini_model: str = "gemini-pro"
    
    # Security
    secret_key: str
    encryption_key: str
    enable_2fa: bool = True
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Redis Cache
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Vector Database
    chroma_persist_dir: str = "./chroma_db"
    embedding_model: str = "all-MiniLM-L6-v2"
    
    # Performance
    max_concurrent_users: int = 5
    response_timeout_seconds: int = 5
    cache_ttl_seconds: int = 3600
    
    # RAG Configuration
    similarity_threshold: float = 0.7
    top_k_results: int = 3
    max_response_length: int = 500
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/chatbot.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
