from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """Application Settings"""
    app_name: str = "Tourism Guide Chatbot"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # API Settings
    api_prefix: str = "/api/v1"
    
    # Server Settings
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    
    # CORS Settings
    allowed_origins: list = ["http://localhost:5173", "http://localhost:3000"]
    
    # Database Settings (if needed)
    database_url: str = "sqlite:///./test.db"
    
    # Supabase Settings
    supabase_url: str = ""
    supabase_key: str = ""
    
    # Groq API Settings
    groq_api_key: str = ""
    groq_model: str = "llama-3-70b-versatile"
    
    # OpenWeatherMap API Settings
    openweather_api_key: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()
