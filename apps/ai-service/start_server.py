#!/usr/bin/env python3
"""
Simple server startup script
"""
import uvicorn
from app.config.settings_simple import settings

if __name__ == "__main__":
    print("Starting AI Ecommerce Server...")
    print(f"Server: http://{settings.HOST}:{settings.PORT}")
    print(f"API documentation: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"WebSocket test endpoint: ws://{settings.HOST}:{settings.PORT}/ws/test")
    print("-" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )