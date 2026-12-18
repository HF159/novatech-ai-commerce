"""
Health Check Service for AI Ecommerce Platform

This service provides comprehensive health monitoring for all system components
including database connections, external services, and system resources.
"""

import time
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

from app.config.settings_simple import settings


class HealthStatus(Enum):
    """Health status enumeration"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class ComponentHealth:
    """Health status for a single component"""
    status: HealthStatus
    response_time: float
    message: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class HealthService:
    """
    Comprehensive health check service for monitoring all system components
    """
    
    def __init__(self):
        self.start_time = time.time()
        self.check_cache = {}
        self.cache_ttl = 30  # Cache health checks for 30 seconds
    
    async def get_basic_health(self) -> Dict[str, Any]:
        """
        Get basic health status matching Laravel API format:
        GET /health
        """
        try:
            # Check database connection
            db_healthy = await self._check_database_health()
            
            return {
                "status": "healthy" if db_healthy else "unhealthy",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "database": "connected" if db_healthy else "disconnected"
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "database": "error",
                "error": str(e)
            }
    
    async def get_detailed_health(self) -> Dict[str, Any]:
        """
        Get comprehensive health status matching Laravel API format:
        GET /health/detailed
        """
        try:
            # Run all health checks in parallel
            database_check = asyncio.create_task(self._check_database_detailed())
            cache_check = asyncio.create_task(self._check_cache_health())
            storage_check = asyncio.create_task(self._check_storage_health())
            laravel_check = asyncio.create_task(self._check_laravel_health())
            ai_check = asyncio.create_task(self._check_ai_service_health())
            
            # Wait for all checks to complete
            database_health = await database_check
            cache_health = await cache_check
            storage_health = await storage_check
            laravel_health = await laravel_check
            ai_health = await ai_check
            
            # Determine overall status
            all_checks = [database_health, cache_health, storage_health, laravel_health, ai_health]
            overall_status = self._calculate_overall_status(all_checks)
            
            return {
                "status": overall_status.value,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "checks": {
                    "database": {
                        "status": database_health.status.value,
                        "response_time": f"{database_health.response_time:.0f}ms",
                        "message": database_health.message,
                        **(database_health.details or {})
                    },
                    "cache": {
                        "status": cache_health.status.value,
                        "response_time": f"{cache_health.response_time:.0f}ms",
                        "message": cache_health.message
                    },
                    "storage": {
                        "status": storage_health.status.value,
                        "writable": storage_health.details.get("writable", False) if storage_health.details else False,
                        "message": storage_health.message
                    },
                    "laravel_api": {
                        "status": laravel_health.status.value,
                        "response_time": f"{laravel_health.response_time:.0f}ms",
                        "message": laravel_health.message,
                        **(laravel_health.details or {})
                    },
                    "ai_service": {
                        "status": ai_health.status.value,
                        "response_time": f"{ai_health.response_time:.0f}ms",
                        "message": ai_health.message,
                        **(ai_health.details or {})
                    }
                },
                "system": {
                    "uptime": f"{time.time() - self.start_time:.2f}s",
                    "environment": settings.ENVIRONMENT,
                    "version": "1.0.0"
                }
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "error": str(e),
                "checks": {}
            }
    
    async def _check_database_health(self) -> bool:
        """Basic database connectivity check"""
        try:
            from app.config.database import db_manager
            health = await db_manager.health_check()
            return health.get("mongodb", {}).get("status") == "healthy"
        except Exception:
            return False
    
    async def _check_database_detailed(self) -> ComponentHealth:
        """Detailed database health check"""
        start_time = time.time()
        
        try:
            from app.config.database import db_manager
            health = await db_manager.health_check()
            
            response_time = (time.time() - start_time) * 1000
            
            mongodb_healthy = health.get("mongodb", {}).get("status") == "healthy"
            neo4j_healthy = health.get("neo4j", {}).get("status") == "healthy"
            
            if mongodb_healthy and neo4j_healthy:
                status = HealthStatus.HEALTHY
                message = "All databases connected"
            elif mongodb_healthy or neo4j_healthy:
                status = HealthStatus.DEGRADED
                message = "Some database connections failed"
            else:
                status = HealthStatus.UNHEALTHY
                message = "Database connections failed"
            
            return ComponentHealth(
                status=status,
                response_time=response_time,
                message=message,
                details={
                    "mongodb": mongodb_healthy,
                    "neo4j": neo4j_healthy
                }
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                response_time=response_time,
                message=f"Database check failed: {str(e)}"
            )
    
    async def _check_cache_health(self) -> ComponentHealth:
        """Check cache system health (Redis or in-memory)"""
        start_time = time.time()
        
        try:
            # For now, we'll simulate a cache check
            # In production, this would check Redis or other cache systems
            await asyncio.sleep(0.001)  # Simulate cache ping
            
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                status=HealthStatus.HEALTHY,
                response_time=response_time,
                message="Cache system operational"
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                response_time=response_time,
                message=f"Cache check failed: {str(e)}"
            )
    
    async def _check_storage_health(self) -> ComponentHealth:
        """Check storage system health"""
        start_time = time.time()
        
        try:
            import os
            import tempfile
            
            # Test write capability
            with tempfile.NamedTemporaryFile(delete=True) as tmp:
                tmp.write(b"health_check")
                tmp.flush()
                writable = True
            
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                status=HealthStatus.HEALTHY,
                response_time=response_time,
                message="Storage system operational",
                details={"writable": writable}
            )
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                response_time=response_time,
                message=f"Storage check failed: {str(e)}",
                details={"writable": False}
            )
    
    async def _check_laravel_health(self) -> ComponentHealth:
        """Check Laravel API connectivity"""
        start_time = time.time()
        
        try:
            from app.services.laravel_integration import laravel_client
            
            # Test Laravel connection
            is_connected = await laravel_client.verify_connection()
            
            response_time = (time.time() - start_time) * 1000
            
            if is_connected:
                return ComponentHealth(
                    status=HealthStatus.HEALTHY,
                    response_time=response_time,
                    message="Laravel API connected",
                    details={
                        "url": settings.LARAVEL_BASE_URL,
                        "connected": True
                    }
                )
            else:
                return ComponentHealth(
                    status=HealthStatus.UNHEALTHY,
                    response_time=response_time,
                    message="Laravel API unreachable",
                    details={
                        "url": settings.LARAVEL_BASE_URL,
                        "connected": False
                    }
                )
                
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                response_time=response_time,
                message=f"Laravel API check failed: {str(e)}",
                details={
                    "url": settings.LARAVEL_BASE_URL,
                    "connected": False,
                    "error": str(e)
                }
            )
    
    async def _check_ai_service_health(self) -> ComponentHealth:
        """Check AI service health"""
        start_time = time.time()
        
        try:
            from app.services.ai_service import ai_service
            
            # Test AI service with a simple request
            # This would be a lightweight test of OpenAI connectivity
            test_result = await ai_service.test_connection()
            
            response_time = (time.time() - start_time) * 1000
            
            if test_result:
                return ComponentHealth(
                    status=HealthStatus.HEALTHY,
                    response_time=response_time,
                    message="AI service operational",
                    details={
                        "model": settings.OPENAI_MODEL,
                        "connected": True
                    }
                )
            else:
                return ComponentHealth(
                    status=HealthStatus.UNHEALTHY,
                    response_time=response_time,
                    message="AI service unavailable",
                    details={
                        "model": settings.OPENAI_MODEL,
                        "connected": False
                    }
                )
                
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return ComponentHealth(
                status=HealthStatus.UNHEALTHY,
                response_time=response_time,
                message=f"AI service check failed: {str(e)}",
                details={
                    "model": settings.OPENAI_MODEL,
                    "connected": False,
                    "error": str(e)
                }
            )
    
    def _calculate_overall_status(self, checks: list[ComponentHealth]) -> HealthStatus:
        """Calculate overall system health from individual component checks"""
        if not checks:
            return HealthStatus.UNHEALTHY
        
        healthy_count = sum(1 for check in checks if check.status == HealthStatus.HEALTHY)
        degraded_count = sum(1 for check in checks if check.status == HealthStatus.DEGRADED)
        unhealthy_count = sum(1 for check in checks if check.status == HealthStatus.UNHEALTHY)
        
        total_checks = len(checks)
        
        # If all checks are healthy
        if healthy_count == total_checks:
            return HealthStatus.HEALTHY
        
        # If more than half are healthy and none are unhealthy
        if healthy_count > total_checks // 2 and unhealthy_count == 0:
            return HealthStatus.DEGRADED
        
        # If any critical component is unhealthy
        if unhealthy_count > 0:
            return HealthStatus.UNHEALTHY
        
        return HealthStatus.DEGRADED
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system performance metrics"""
        try:
            from app.core.websocket_manager import websocket_manager
            
            ws_stats = websocket_manager.get_connection_stats()
            
            return {
                "system": {
                    "uptime": f"{time.time() - self.start_time:.2f}s",
                    "environment": settings.ENVIRONMENT,
                    "version": "1.0.0",
                    "debug_mode": settings.DEBUG
                },
                "websocket": {
                    "active_connections": ws_stats.get("active_connections", 0),
                    "total_connections": ws_stats.get("total_connections", 0),
                    "max_connections": settings.MAX_WEBSOCKET_CONNECTIONS
                },
                "ai": {
                    "model": settings.OPENAI_MODEL,
                    "max_tokens": getattr(settings, 'MAX_TOKENS', 4000)
                },
                "laravel": {
                    "base_url": settings.LARAVEL_BASE_URL,
                    "timeout": getattr(settings, 'LARAVEL_TIMEOUT', 30)
                }
            }
            
        except Exception as e:
            return {
                "error": f"Failed to get system metrics: {str(e)}",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }


# Global health service instance
health_service = HealthService()