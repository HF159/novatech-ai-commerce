"""
Application Settings Configuration

Environment variables and configuration management for the AI ecommerce service.
Supports development, staging, and production environments.
"""

from typing import List, Optional, Any, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
import os
from pathlib import Path

class Settings(BaseSettings):
    """
    Application settings with environment variable support
    """
    
    # Application Configuration
    APP_NAME: str = "AI Ecommerce Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 3001
    WORKERS: int = 1
    
    # Security Configuration
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    
    # CORS Configuration
    ALLOWED_ORIGINS: Union[str, List[str]] = [
        "http://localhost:3000",  # React development
        "http://localhost:3001",  # React production
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001"
    ]
    ALLOWED_HOSTS: Union[str, List[str]] = ["*"]
    
    # OpenAI Configuration
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_VOICE_MODEL: str = "tts-1-hd"
    OPENAI_WHISPER_MODEL: str = "whisper-1"
    OPENAI_MAX_TOKENS: int = 1000
    OPENAI_TEMPERATURE: float = 0.7
    
    # Laravel Integration
    LARAVEL_BASE_URL: str
    LARAVEL_JWT_SECRET: str
    LARAVEL_SERVICE_TOKEN: str
    LARAVEL_TIMEOUT: int = 30
    
    # Database Configuration - MongoDB
    MONGODB_URL: str
    MONGODB_DATABASE: str = "ai_ecommerce"
    MONGODB_MIN_POOL_SIZE: int = 10
    MONGODB_MAX_POOL_SIZE: int = 100
    
    # Database Configuration - Neo4j
    NEO4J_URL: str
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str
    NEO4J_DATABASE: str = "neo4j"
    NEO4J_MAX_POOL_SIZE: int = 50
    
    # Redis Configuration (Optional)
    REDIS_URL: Optional[str] = None
    REDIS_EXPIRE_SECONDS: int = 3600
    
    # WebSocket Configuration
    WEBSOCKET_HOST: str = "0.0.0.0"
    WEBSOCKET_PORT: int = 8001
    MAX_WEBSOCKET_CONNECTIONS: int = 1000
    WEBSOCKET_TIMEOUT: int = 30
    
    # AI Service Configuration
    MAX_CONVERSATION_HISTORY: int = 15
    MAX_FUNCTION_CALLS: int = 5
    AI_RESPONSE_TIMEOUT: int = 30
    RECOMMENDATION_LIMIT: int = 10
    
    # Rate Limiting Configuration
    RATE_LIMIT_PER_MINUTE: int = 60
    AI_RATE_LIMIT_PER_MINUTE: int = 10
    VOICE_RATE_LIMIT_PER_MINUTE: int = 5
    
    # Mobile App Configuration
    MOBILE_APP_SECRET: str
    PUSH_NOTIFICATION_KEY: Optional[str] = None
    
    # ElevenLabs Voice Service Configuration
    ELEVENLABS_API_KEY: Optional[str] = None
    ELEVENLABS_DEFAULT_VOICE_ID: str = "21m00Tcm4TlvDq8ikWAM"  # Default voice
    VOICE_QUOTA_FREE_CHARACTERS: int = 10000
    VOICE_QUOTA_FREE_MINUTES: float = 10.0
    
    # Monitoring and Logging
    LOG_LEVEL: str = "INFO"
    SENTRY_DSN: Optional[str] = None
    ENABLE_METRICS: bool = True
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_AUDIO_TYPES: Union[str, List[str]] = ["audio/wav", "audio/mp3", "audio/m4a"]
    
    # Business Intelligence Configuration
    ANALYTICS_RETENTION_DAYS: int = 365
    FORECAST_HORIZON_DAYS: int = 30
    MIN_DATA_POINTS_FORECAST: int = 7
    
    # Performance Configuration
    DATABASE_POOL_SIZE: int = 20
    HTTP_CLIENT_TIMEOUT: int = 30
    CACHE_TTL_SECONDS: int = 300
    
    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v
    
    @field_validator("ALLOWED_AUDIO_TYPES", mode="before")
    @classmethod
    def parse_audio_types(cls, v):
        if isinstance(v, str):
            return [audio_type.strip() for audio_type in v.split(",")]
        return v
    
    @field_validator("DEBUG", mode="before")
    @classmethod
    def parse_debug(cls, v):
        if isinstance(v, str):
            return v.lower() in ("true", "1", "yes", "on")
        return v
    
    @field_validator("OPENAI_API_KEY")
    @classmethod
    def validate_openai_key(cls, v):
        if not v or not v.startswith("sk-"):
            raise ValueError("Valid OpenAI API key is required")
        return v
    
    @field_validator("LARAVEL_BASE_URL")
    @classmethod
    def validate_laravel_url(cls, v):
        if not v or not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("Valid Laravel base URL is required")
        return v.rstrip("/")
    
    @field_validator("MONGODB_URL")
    @classmethod
    def validate_mongodb_url(cls, v):
        if not v or not v.startswith("mongodb"):
            raise ValueError("Valid MongoDB URL is required")
        return v
    
    @field_validator("NEO4J_URL")
    @classmethod
    def validate_neo4j_url(cls, v):
        if not v or not v.startswith("bolt://"):
            raise ValueError("Valid Neo4j bolt URL is required")
        return v
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "env_nested_delimiter": "__",
        "extra": "allow"
    }

# Environment-specific configurations
class DevelopmentSettings(Settings):
    """Development environment settings"""
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    WORKERS: int = 1
    
class ProductionSettings(Settings):
    """Production environment settings"""
    DEBUG: bool = False
    LOG_LEVEL: str = "WARNING"
    WORKERS: int = 4
    ALLOWED_HOSTS: Union[str, List[str]] = []  # Should be configured for production

class TestingSettings(Settings):
    """Testing environment settings"""
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    MONGODB_URL: str = "mongodb://localhost:27017/ai_ecommerce_test"
    NEO4J_DATABASE: str = "test"

def get_settings() -> Settings:
    """
    Get settings based on environment
    """
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    if env == "production":
        return ProductionSettings()
    elif env == "testing":
        return TestingSettings()
    else:
        return DevelopmentSettings()

# Export the appropriate settings
settings = get_settings()