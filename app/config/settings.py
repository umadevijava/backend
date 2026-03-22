"""Application Settings Configuration"""

from pydantic_settings import BaseSettings
from typing import List
import os
import json


class Settings(BaseSettings):
    """Application settings"""
    
    # Server configuration
    server_host: str = "127.0.0.1"
    server_port: int = 8000
    debug: bool = True
    
    # API configuration
    api_prefix: str = "/api/v1"
    app_version: str = "1.0.0"
    
    # CORS configuration
    allowed_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Database configuration
    database_url: str = "sqlite:///./test.db"
    
    # Groq API Configuration
    groq_api_key: str = ""
    groq_model: str = "gemma-7b-it"
    
    # OpenWeatherMap API Configuration
    openweather_api_key: str = ""
    
    # Supabase Configuration
    supabase_url: str = ""
    supabase_key: str = ""
    
    # RAG Configuration
    rag_data_folder: str = "data"
    rag_chunk_size: int = 500
    rag_chunk_overlap: int = 100
    rag_top_k: int = 5
    rag_min_response_length: int = 1000
    rag_enable_evaluation: bool = True
    
    class Config:
        """Pydantic config"""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
_settings = None


def get_settings() -> Settings:
    """Get application settings"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """Reload settings from environment"""
    global _settings
    _settings = Settings()
    return _settings
