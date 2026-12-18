"""
Health Check API Endpoints

Provides health monitoring endpoints compatible with Laravel API format:
- GET /health - Basic health check
- GET /health/detailed - Comprehensive health check with all components
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any

from app.services.health_service import health_service

router = APIRouter()


@router.get("/health", response_model=Dict[str, Any])
async def basic_health_check():
    """
    Basic API health check
    
    Returns:
        - status: "healthy" or "unhealthy"
        - timestamp: Current UTC timestamp
        - database: "connected" or "disconnected"
    
    Matches Laravel API format:
    GET /health
    """
    try:
        health_status = await health_service.get_basic_health()
        
        # Return 200 for healthy, 503 for unhealthy
        if health_status["status"] == "unhealthy":
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=health_status
            )
        
        return health_status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": "2024-01-15T10:30:00Z"
            }
        )


@router.get("/health/detailed", response_model=Dict[str, Any])
async def detailed_health_check():
    """
    Comprehensive health check with all components
    
    Returns detailed health status including:
    - Overall system status
    - Database connectivity (MongoDB, Neo4j)
    - Cache system status
    - Storage system status
    - Laravel API connectivity
    - AI service status
    - System metrics
    
    Matches Laravel API format:
    GET /health/detailed
    """
    try:
        health_status = await health_service.get_detailed_health()
        
        # Return 200 for healthy, 503 for unhealthy/degraded
        if health_status["status"] in ["unhealthy", "degraded"]:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=health_status
            )
        
        return health_status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": "2024-01-15T10:30:00Z",
                "checks": {}
            }
        )


@router.get("/metrics", response_model=Dict[str, Any])
async def get_system_metrics():
    """
    Get system performance metrics
    
    Returns:
        - System information and uptime
        - WebSocket connection statistics
        - AI service configuration
        - Laravel API configuration
    """
    try:
        metrics = await health_service.get_system_metrics()
        return metrics
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": f"Failed to retrieve metrics: {str(e)}",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        )


@router.get("/status", response_model=Dict[str, Any])
async def get_service_status():
    """
    Get service status and configuration information
    
    Returns:
        - Service information
        - Feature availability
        - Configuration details
    """
    try:
        from app.config.settings_simple import settings
        
        return {
            "service": "AI Ecommerce Service",
            "version": "1.0.0",
            "status": "operational",
            "environment": settings.ENVIRONMENT,
            "features": {
                "ai_chat": True,
                "product_recommendations": True,
                "business_intelligence": True,
                "voice_assistant": True,
                "websocket_support": True,
                "laravel_integration": True
            },
            "configuration": {
                "debug_mode": settings.DEBUG,
                "ai_model": settings.OPENAI_MODEL,
                "max_websocket_connections": settings.MAX_WEBSOCKET_CONNECTIONS,
                "laravel_base_url": settings.LARAVEL_BASE_URL
            },
            "endpoints": {
                "health": {
                    "basic": "/health",
                    "detailed": "/health/detailed"
                },
                "api": {
                    "rest": "/api/v1/",
                    "websocket": "/ws/"
                },
                "documentation": "/docs" if settings.DEBUG else None
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": f"Failed to retrieve service status: {str(e)}",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        )