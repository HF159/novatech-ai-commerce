"""
FastAPI Middleware Components

Rate limiting, logging, CORS, and security middleware for the AI ecommerce service.
"""

import time
import logging
import json
import asyncio
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
import uuid

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.base import BaseHTTPMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from starlette.middleware.sessions import SessionMiddleware
from starlette.types import ASGIApp, Scope, Receive, Send

from app.config.settings_simple import settings

logger = logging.getLogger(__name__)

class RateLimitingMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware with Redis-like in-memory storage"""
    
    def __init__(
        self,
        app: ASGIApp,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000,
        burst_limit: int = 10
    ):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.burst_limit = burst_limit
        
        # In-memory storage (in production, use Redis)
        self.request_counts = defaultdict(lambda: {
            "minute": deque(),
            "hour": deque(),
            "burst": deque()
        })
        
        # Cleanup task
        self._cleanup_task = None
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get client identifier
        client_id = self._get_client_id(request)
        current_time = time.time()
        
        # Check rate limits
        if await self._is_rate_limited(client_id, current_time):
            return Response(
                content=json.dumps({
                    "error": "Rate limit exceeded",
                    "retry_after": 60
                }),
                status_code=429,
                headers={
                    "Content-Type": "application/json",
                    "Retry-After": "60"
                }
            )
        
        # Record request
        await self._record_request(client_id, current_time)
        
        # Process request
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Add rate limit headers
        remaining = await self._get_remaining_requests(client_id, current_time)
        response.headers["X-RateLimit-Limit"] = str(self.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(current_time + 60))
        response.headers["X-Process-Time"] = str(round(process_time, 4))
        
        return response
    
    def _get_client_id(self, request: Request) -> str:
        """Get client identifier for rate limiting"""
        # Priority: User ID > API Key > IP Address
        if hasattr(request.state, "user") and request.state.user:
            return f"user:{request.state.user.user_id}"
        
        # Check for API key in headers
        api_key = request.headers.get("X-API-Key")
        if api_key:
            return f"api:{api_key}"
        
        # Fallback to IP address
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"
        
        return f"ip:{client_ip}"
    
    async def _is_rate_limited(self, client_id: str, current_time: float) -> bool:
        """Check if client is rate limited"""
        client_data = self.request_counts[client_id]
        
        # Clean old entries
        self._cleanup_old_entries(client_data, current_time)
        
        # Check burst limit (last 10 seconds)
        burst_window = current_time - 10
        burst_count = sum(1 for t in client_data["burst"] if t > burst_window)
        if burst_count >= self.burst_limit:
            return True
        
        # Check minute limit
        minute_window = current_time - 60
        minute_count = sum(1 for t in client_data["minute"] if t > minute_window)
        if minute_count >= self.requests_per_minute:
            return True
        
        # Check hour limit
        hour_window = current_time - 3600
        hour_count = sum(1 for t in client_data["hour"] if t > hour_window)
        if hour_count >= self.requests_per_hour:
            return True
        
        return False
    
    async def _record_request(self, client_id: str, current_time: float):
        """Record a request for rate limiting"""
        client_data = self.request_counts[client_id]
        client_data["burst"].append(current_time)
        client_data["minute"].append(current_time)
        client_data["hour"].append(current_time)
    
    async def _get_remaining_requests(self, client_id: str, current_time: float) -> int:
        """Get remaining requests for the current minute"""
        client_data = self.request_counts[client_id]
        minute_window = current_time - 60
        minute_count = sum(1 for t in client_data["minute"] if t > minute_window)
        return max(0, self.requests_per_minute - minute_count)
    
    def _cleanup_old_entries(self, client_data: Dict, current_time: float):
        """Remove old entries from deques"""
        # Clean burst (10 seconds)
        burst_cutoff = current_time - 10
        while client_data["burst"] and client_data["burst"][0] <= burst_cutoff:
            client_data["burst"].popleft()
        
        # Clean minute (60 seconds)
        minute_cutoff = current_time - 60
        while client_data["minute"] and client_data["minute"][0] <= minute_cutoff:
            client_data["minute"].popleft()
        
        # Clean hour (3600 seconds)
        hour_cutoff = current_time - 3600
        while client_data["hour"] and client_data["hour"][0] <= hour_cutoff:
            client_data["hour"].popleft()

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Comprehensive request logging middleware"""
    
    def __init__(self, app: ASGIApp, log_level: str = "INFO"):
        super().__init__(app)
        self.logger = logging.getLogger("fastapi.requests")
        self.logger.setLevel(getattr(logging, log_level.upper()))
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Start time
        start_time = time.time()
        
        # Log incoming request
        await self._log_request(request, request_id)
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response
            await self._log_response(request, response, request_id, process_time)
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            await self._log_error(request, e, request_id, process_time)
            raise
    
    async def _log_request(self, request: Request, request_id: str):
        """Log incoming request details"""
        # Get client info
        client_ip = self._get_client_ip(request)
        user_agent = request.headers.get("User-Agent", "Unknown")
        
        # Get user info if available
        user_id = "anonymous"
        if hasattr(request.state, "user") and request.state.user:
            user_id = request.state.user.user_id
        
        # Log request
        self.logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"from {client_ip} (User: {user_id})",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query_params": str(request.query_params),
                "client_ip": client_ip,
                "user_agent": user_agent,
                "user_id": user_id,
                "timestamp": datetime.now().isoformat()
            }
        )
    
    async def _log_response(
        self, 
        request: Request, 
        response: Response, 
        request_id: str, 
        process_time: float
    ):
        """Log response details"""
        self.logger.info(
            f"[{request_id}] {response.status_code} "
            f"({process_time:.3f}s)",
            extra={
                "request_id": request_id,
                "status_code": response.status_code,
                "process_time": process_time,
                "response_size": len(response.body) if hasattr(response, "body") else 0
            }
        )
    
    async def _log_error(
        self, 
        request: Request, 
        error: Exception, 
        request_id: str, 
        process_time: float
    ):
        """Log error details"""
        self.logger.error(
            f"[{request_id}] ERROR: {str(error)} "
            f"({process_time:.3f}s)",
            extra={
                "request_id": request_id,
                "error_type": type(error).__name__,
                "error_message": str(error),
                "process_time": process_time
            },
            exc_info=True
        )
    
    def _get_client_ip(self, request: Request) -> str:
        """Get real client IP address"""
        # Check for forwarded headers
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https://api.openai.com"
        )
        
        # Add HSTS header for HTTPS
        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )
        
        return response

class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Global error handling middleware"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.logger = logging.getLogger("fastapi.errors")
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            response = await call_next(request)
            return response
            
        except HTTPException:
            # Let FastAPI handle HTTP exceptions
            raise
            
        except Exception as e:
            # Log unexpected errors
            request_id = getattr(request.state, "request_id", "unknown")
            self.logger.error(
                f"[{request_id}] Unhandled exception: {str(e)}",
                exc_info=True,
                extra={
                    "request_id": request_id,
                    "path": request.url.path,
                    "method": request.method,
                    "error_type": type(e).__name__
                }
            )
            
            # Return generic error response
            error_response = {
                "error": "Internal server error",
                "request_id": request_id,
                "timestamp": datetime.now().isoformat()
            }
            
            if settings.DEBUG:
                error_response["detail"] = str(e)
            
            return Response(
                content=json.dumps(error_response),
                status_code=500,
                headers={"Content-Type": "application/json"}
            )

class MetricsMiddleware(BaseHTTPMiddleware):
    """Collect application metrics"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.metrics = {
            "requests_total": 0,
            "requests_by_method": defaultdict(int),
            "requests_by_status": defaultdict(int),
            "requests_by_endpoint": defaultdict(int),
            "response_times": deque(maxlen=1000),  # Keep last 1000 response times
            "errors_total": 0,
            "active_requests": 0
        }
        self._lock = asyncio.Lock()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Increment active requests
        async with self._lock:
            self.metrics["active_requests"] += 1
            self.metrics["requests_total"] += 1
            self.metrics["requests_by_method"][request.method] += 1
            self.metrics["requests_by_endpoint"][request.url.path] += 1
        
        try:
            response = await call_next(request)
            
            # Record metrics
            process_time = time.time() - start_time
            async with self._lock:
                self.metrics["requests_by_status"][response.status_code] += 1
                self.metrics["response_times"].append(process_time)
                if response.status_code >= 400:
                    self.metrics["errors_total"] += 1
            
            return response
            
        except Exception as e:
            # Record error metrics
            async with self._lock:
                self.metrics["errors_total"] += 1
                self.metrics["requests_by_status"][500] += 1
            raise
            
        finally:
            # Decrement active requests
            async with self._lock:
                self.metrics["active_requests"] -= 1
    
    async def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        async with self._lock:
            response_times = list(self.metrics["response_times"])
            
            if response_times:
                avg_response_time = sum(response_times) / len(response_times)
                p95_response_time = sorted(response_times)[int(len(response_times) * 0.95)]
            else:
                avg_response_time = 0
                p95_response_time = 0
            
            return {
                "requests_total": self.metrics["requests_total"],
                "requests_by_method": dict(self.metrics["requests_by_method"]),
                "requests_by_status": dict(self.metrics["requests_by_status"]),
                "requests_by_endpoint": dict(self.metrics["requests_by_endpoint"]),
                "errors_total": self.metrics["errors_total"],
                "active_requests": self.metrics["active_requests"],
                "avg_response_time": round(avg_response_time, 4),
                "p95_response_time": round(p95_response_time, 4),
                "error_rate": (
                    self.metrics["errors_total"] / self.metrics["requests_total"] * 100
                    if self.metrics["requests_total"] > 0 else 0
                )
            }

def setup_middleware(app: FastAPI) -> FastAPI:
    """Configure all middleware for the FastAPI application"""
    
    # Add session middleware
    app.add_middleware(
        SessionMiddleware,
        secret_key=settings.SECRET_KEY,
        max_age=86400,  # 24 hours
        same_site="lax",
        https_only=settings.ENVIRONMENT == "production"
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-RateLimit-Remaining"]
    )
    
    # Add trusted host middleware
    if settings.ENVIRONMENT == "production":
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.ALLOWED_HOSTS
        )
    
    # Add GZip compression
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Add custom middleware (order matters - last added runs first)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(ErrorHandlingMiddleware)
    
    # Add metrics middleware
    metrics_middleware = MetricsMiddleware(app)
    app.add_middleware(MetricsMiddleware)
    
    # Add request logging
    app.add_middleware(
        RequestLoggingMiddleware,
        log_level="INFO" if settings.DEBUG else "WARNING"
    )
    
    # Add rate limiting
    app.add_middleware(
        RateLimitingMiddleware,
        requests_per_minute=settings.RATE_LIMIT_PER_MINUTE,
        requests_per_hour=settings.RATE_LIMIT_PER_HOUR,
        burst_limit=settings.RATE_LIMIT_BURST
    )
    
    # Store metrics middleware instance for access
    app.state.metrics_middleware = metrics_middleware
    
    return app