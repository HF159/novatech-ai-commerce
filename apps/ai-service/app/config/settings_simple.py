#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simplified Settings Configuration

Simple environment configuration that works without complex .env parsing.
"""

import os
from typing import List
from pathlib import Path
from dotenv import load_dotenv

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Explicitly load .env file from project root
env_file = PROJECT_ROOT / ".env"
if env_file.exists():
    load_dotenv(env_file, override=True)
    print(f"SUCCESS: Loaded .env from: {env_file}")
else:
    print(f"WARNING: .env file not found at: {env_file}")
    # Try loading from current directory as fallback
    load_dotenv(override=True)

class SimpleSettings:
    """Simplified settings class that doesn't require complex parsing"""
    
    def __init__(self):
        # Application Configuration
        self.APP_NAME = "AI Ecommerce Service"
        self.APP_VERSION = "1.0.0"
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        self.DEBUG = os.getenv("DEBUG", "true").lower() in ("true", "1", "yes", "on")
        
        # Security
        self.SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
        
        # JWT Configuration (fallback/service tokens only - primary auth is Laravel Sanctum)
        self.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "fallback-jwt-secret-for-service-tokens")
        self.JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
        self.JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "24"))
        
        # Server Configuration
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "3001"))
        self.WORKERS = int(os.getenv("WORKERS", "1"))
        
        # OpenAI Configuration
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-dummy-key-for-local-development")
        self.OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
        self.OPENAI_VOICE_MODEL = os.getenv("OPENAI_VOICE_MODEL", "tts-1")  # Faster TTS model for reduced latency
        self.OPENAI_WHISPER_MODEL = os.getenv("OPENAI_WHISPER_MODEL", "whisper-1")
        self.WHISPER_LANGUAGE = os.getenv("WHISPER_LANGUAGE", "en")  # Force English by default to prevent language confusion
        self.OPENAI_MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "4000"))
        self.OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
        self.OPENAI_TIMEOUT = int(os.getenv("OPENAI_TIMEOUT", "30"))
        
        # Laravel Sanctum Integration
        self.LARAVEL_BASE_URL = os.getenv("LARAVEL_BASE_URL", "http://localhost:8000")
        self.LARAVEL_SERVICE_TOKEN = os.getenv("LARAVEL_SERVICE_TOKEN", "your-service-token")
        self.LARAVEL_TIMEOUT = int(os.getenv("LARAVEL_TIMEOUT", "30"))
        
        # Note: Laravel Sanctum uses APP_KEY for token encryption/decryption
        # FastAPI cannot decode Sanctum tokens locally - must validate via Laravel API
        
        # Service-to-Service Authentication
        self.SERVICE_API_KEY = os.getenv("SERVICE_API_KEY", "your-service-api-key-change-in-production")
        
        # MongoDB Configuration
        self.MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017/ai_ecommerce_dev")
        self.MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "ai_ecommerce_dev")
        self.MONGODB_MIN_POOL_SIZE = int(os.getenv("MONGODB_MIN_POOL_SIZE", "10"))
        self.MONGODB_MAX_POOL_SIZE = int(os.getenv("MONGODB_MAX_POOL_SIZE", "100"))
        
        # Neo4j Configuration
        self.NEO4J_URL = os.getenv("NEO4J_URL", "bolt://localhost:7687")
        self.NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
        self.NEO4J_USER = self.NEO4J_USERNAME  # Alias for compatibility
        self.NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")
        self.NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")
        self.NEO4J_MAX_POOL_SIZE = int(os.getenv("NEO4J_MAX_POOL_SIZE", "50"))
        
        # Redis Configuration (Optional)
        self.REDIS_URL = os.getenv("REDIS_URL")  # None by default - Redis is optional
        self.REDIS_EXPIRE_SECONDS = int(os.getenv("REDIS_EXPIRE_SECONDS", "3600"))
        
        # WebSocket Configuration
        self.WEBSOCKET_HOST = os.getenv("WEBSOCKET_HOST", "0.0.0.0")
        self.WEBSOCKET_PORT = int(os.getenv("WEBSOCKET_PORT", "8001"))
        self.MAX_WEBSOCKET_CONNECTIONS = int(os.getenv("MAX_WEBSOCKET_CONNECTIONS", "1000"))
        self.WEBSOCKET_TIMEOUT = int(os.getenv("WEBSOCKET_TIMEOUT", "30"))
        
        # CORS Configuration
        allowed_origins_str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:3001")
        self.ALLOWED_ORIGINS = [origin.strip() for origin in allowed_origins_str.split(",")]
        
        allowed_hosts_str = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1,0.0.0.0")
        self.ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_str.split(",")]
        
        # Rate Limiting
        self.RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
        self.RATE_LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "1000"))
        self.RATE_LIMIT_BURST = int(os.getenv("RATE_LIMIT_BURST", "10"))
        
        
        # Monitoring and Logging
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.SENTRY_DSN = os.getenv("SENTRY_DSN")
        self.ENABLE_METRICS = os.getenv("ENABLE_METRICS", "true").lower() in ("true", "1", "yes", "on")
        
        # File Upload Configuration
        self.MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", str(10 * 1024 * 1024)))  # 10MB
        
        audio_types_str = os.getenv("ALLOWED_AUDIO_TYPES", "audio/wav,audio/mp3,audio/m4a")
        self.ALLOWED_AUDIO_TYPES = [audio_type.strip() for audio_type in audio_types_str.split(",")]
        
        
        # Performance Configuration
        self.DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "20"))
        self.HTTP_CLIENT_TIMEOUT = int(os.getenv("HTTP_CLIENT_TIMEOUT", "30"))
        self.CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "300"))
        
        # AI Service Configuration
        self.MAX_CONVERSATION_HISTORY = int(os.getenv("MAX_CONVERSATION_HISTORY", "15"))
        self.MAX_FUNCTION_CALLS = int(os.getenv("MAX_FUNCTION_CALLS", "5"))
        self.AI_RESPONSE_TIMEOUT = int(os.getenv("AI_RESPONSE_TIMEOUT", "30"))
        self.RECOMMENDATION_LIMIT = int(os.getenv("RECOMMENDATION_LIMIT", "10"))
        
        # Business Intelligence Configuration
        self.FORECAST_HORIZON_DAYS = int(os.getenv("FORECAST_HORIZON_DAYS", "30"))
        self.MIN_DATA_POINTS_FORECAST = int(os.getenv("MIN_DATA_POINTS_FORECAST", "7"))
        self.ANALYTICS_RETENTION_DAYS = int(os.getenv("ANALYTICS_RETENTION_DAYS", "365"))
        
        # ElevenLabs Voice Service Configuration
        self.ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
        self.ELEVENLABS_DEFAULT_VOICE_ID = os.getenv("ELEVENLABS_DEFAULT_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
        self.VOICE_QUOTA_FREE_CHARACTERS = int(os.getenv("VOICE_QUOTA_FREE_CHARACTERS", "10000"))
        self.VOICE_QUOTA_FREE_MINUTES = float(os.getenv("VOICE_QUOTA_FREE_MINUTES", "10.0"))

# Create settings instance
settings = SimpleSettings()