"""
FastAPI AI Ecommerce Service - Main Application

This is the core FastAPI application that serves both:
- WebSocket connections for React chat widget
- REST API endpoints for Flutter business intelligence app
"""

import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Request, status, WebSocket, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.config.settings_simple import settings
from app.config.database import init_databases, close_databases
from app.core.websocket_manager import websocket_manager
from app.tasks.scheduler import task_scheduler
from app.services.business_chat_service import business_chat_service
from app.services.action_timeout_service import action_timeout_service

# Import routers
from app.api.v1.auth import router as auth_router
from app.api.v1.chat import router as chat_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.business import router as business_router
from app.api.v1.business_ai import router as business_ai_router
from app.api.v1.flutter_business import router as flutter_business_router
from app.api.v1.voice import router as voice_router
from app.api.v1.events import router as events_router
from app.api.v1.health import router as health_router
from app.api.v1.products import router as products_router
from app.api.v1.categories import router as categories_router
from app.api.v1.cart import router as cart_router
from app.api.v1.advanced_memory import router as advanced_memory_router
from app.api.v1.business_hours import router as business_hours_router
from app.api.v1.voice_calls import router as voice_calls_router
from app.api.v1.realtime_voice import router as realtime_voice_router
from app.api.v1.flutter_orders import router as flutter_orders_router
from app.api.v1.flutter_dashboard import router as flutter_dashboard_router
from app.api.v1.admin_chat import router as admin_chat_router
from app.api.v1.ai_actions import router as ai_actions_router
from app.api.v1.owner_chat import router as owner_chat_router
from app.api.websocket.chat import router as websocket_router
from app.api.websocket.admin_chat import router as admin_websocket_router

# Import new ChatGPT-style endpoints
from app.api.v1.conversation import router as conversation_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.unified_notifications import router as unified_notifications_router
from app.api.websocket.conversation import router as conversation_websocket_router

# Configure logging properly
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),  # Ensure console output
    ],
    force=True  # Override any existing logging configuration
)

# Set specific loggers to ensure they show up
logging.getLogger("app").setLevel(logging.INFO)
logging.getLogger("app.main").setLevel(logging.INFO)
logging.getLogger("app.config.database").setLevel(logging.INFO)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Test logging directly - this should definitely show up
    logging.getLogger().info("🚀 LIFESPAN: Starting application...")
    
    # Startup  
    logger.info("🚀 ======================================")
    logger.info("🚀 STARTING AI ECOMMERCE SERVICE") 
    logger.info("🚀 ======================================")
    
    try:
        # Initialize database connections
        logger.info("📊 STEP 1: Database Initialization")
        await init_databases()
        
        # Start WebSocket manager
        logger.info("🔌 STEP 2: WebSocket Manager")
        await websocket_manager.start()
        logger.info("✅ WebSocket manager started")
        
        # Start task scheduler for Neo4j background tasks
        logger.info("⏰ STEP 3: Background Task Scheduler")
        await task_scheduler.start()
        logger.info("✅ Background task scheduler started")
        
        # Initialize business chat service
        logger.info("💼 STEP 4: Business Chat Service")
        await business_chat_service.initialize()
        logger.info("✅ Business chat service initialized")
        
        # Start action timeout service for AI actions
        logger.info("⏰ STEP 5: Action Timeout Service")
        await action_timeout_service.start()
        logger.info("✅ Action timeout service started")
        
        # Show service status
        logger.info("🎉 ======================================")
        logger.info("🎉 AI ECOMMERCE SERVICE READY!")
        logger.info("🎉 ======================================")
        logger.info(f"🔗 WebSocket Voice Stream: ws://0.0.0.0:{settings.PORT}/ws/voice/stream")
        logger.info(f"📚 API Documentation: http://0.0.0.0:{settings.PORT}/docs")
        logger.info(f"💡 Health Check: http://0.0.0.0:{settings.PORT}/health")
        logger.info(f"🎤 Voice Capabilities: http://0.0.0.0:{settings.PORT}/api/v1/realtime-voice/capabilities")
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI Ecommerce Service...")
    
    try:
        # Stop action timeout service
        await action_timeout_service.stop()
        logger.info("Action timeout service stopped")
        
        # Stop business chat service
        await business_chat_service.shutdown()
        logger.info("Business chat service stopped")
        
        # Stop task scheduler
        await task_scheduler.stop()
        logger.info("Background task scheduler stopped")
        
        # Stop WebSocket manager
        await websocket_manager.stop()
        logger.info("WebSocket manager stopped")
        
        # Close database connections
        await close_databases()
        logger.info("Database connections closed")
        
        logger.info("AI Ecommerce Service shut down successfully")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}")

def create_application() -> FastAPI:
    """
    Create and configure FastAPI application
    """
    app = FastAPI(
        title="AI Ecommerce Service",
        description="AI-powered ecommerce extension service with chat and business intelligence",
        version="1.0.0",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*"]
    )

    # Add trusted host middleware
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )

    # Add request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        
        # Log request
        logger.info(f"Request: {request.method} {request.url}")
        
        # Process request
        response = await call_next(request)
        
        # Log response
        process_time = time.time() - start_time
        logger.info(f"Response: {response.status_code} - {process_time:.3f}s")
        
        return response

    # Add global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Global exception: {str(exc)}", exc_info=True)
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "Internal server error",
                "message": "An unexpected error occurred",
                "request_id": getattr(request.state, "request_id", "unknown")
            }
        )

    # Request logging middleware will be added after app creation

    return app

# Initialize FastAPI application
app = create_application()

# Mount API routes
app.include_router(
    auth_router, 
    prefix="/api/v1/auth", 
    tags=["Authentication"]
)

app.include_router(
    chat_router, 
    prefix="/api/v1/chat", 
    tags=["Chat"]
)

app.include_router(
    recommendations_router, 
    prefix="/api/v1/recommendations", 
    tags=["Recommendations"]
)

app.include_router(
    business_router, 
    prefix="/api/v1/business", 
    tags=["Business Intelligence"]
)

app.include_router(
    business_ai_router, 
    prefix="/api/v1", 
    tags=["Business AI - Owner Only"]
)

app.include_router(
    flutter_business_router, 
    prefix="/api/v1", 
    tags=["Flutter Business App"]
)

app.include_router(
    voice_router, 
    prefix="/api/v1/voice", 
    tags=["Voice Assistant"]
)

app.include_router(
    events_router, 
    prefix="/api/v1", 
    tags=["Events & Tracking"]
)

# Mount health check routes
app.include_router(
    health_router, 
    prefix="/api/v1", 
    tags=["Health & Monitoring"]
)

# Mount enhanced product routes
app.include_router(
    products_router, 
    prefix="/api/v1", 
    tags=["Products - Enhanced"]
)

# Mount enhanced category routes
app.include_router(
    categories_router, 
    prefix="/api/v1", 
    tags=["Categories - Enhanced"]
)

# Mount cart management routes
app.include_router(
    cart_router, 
    prefix="/api/v1", 
    tags=["Cart Management"]
)

# Mount advanced memory management routes
app.include_router(
    advanced_memory_router, 
    prefix="/api/v1/memory", 
    tags=["Advanced Memory Management"]
)

# Mount business hours management routes
app.include_router(
    business_hours_router, 
    prefix="/api/v1/business-hours", 
    tags=["Business Hours Management"]
)

# Mount voice call integration routes
app.include_router(
    voice_calls_router, 
    prefix="/api/v1/voice-calls", 
    tags=["Voice Call Integration"]
)

# Mount real-time voice streaming routes
app.include_router(
    realtime_voice_router, 
    prefix="/api/v1", 
    tags=["Real-Time Voice Streaming"]
)

# Mount Flutter-specific routes for mobile app
app.include_router(
    flutter_orders_router, 
    prefix="/api/v1/flutter/orders", 
    tags=["Flutter Orders"]
)

app.include_router(
    flutter_dashboard_router, 
    prefix="/api/v1/flutter/dashboard", 
    tags=["Flutter Dashboard"]
)

# Mount admin chat management routes
app.include_router(
    admin_chat_router, 
    prefix="/api/v1/admin/chat", 
    tags=["Admin Chat Management"]
)

# Mount AI actions management routes
app.include_router(
    ai_actions_router, 
    prefix="/api/v1/ai-actions", 
    tags=["AI Actions Management"]
)

# Mount owner chat routes with AI actions
app.include_router(
    owner_chat_router, 
    prefix="/api/v1/owner/chat", 
    tags=["Owner Chat with AI Actions"]
)

# Mount new ChatGPT-style conversation endpoints
app.include_router(
    conversation_router, 
    prefix="/api/v1/conversation", 
    tags=["ChatGPT-Style Conversation"]
)

app.include_router(
    notifications_router, 
    prefix="/api/v1/notifications", 
    tags=["Enhanced Notifications"]
)

app.include_router(
    unified_notifications_router, 
    prefix="/api/v1/unified-notifications", 
    tags=["Unified Notifications & Actions"]
)

# Mount WebSocket routes
app.include_router(
    websocket_router, 
    prefix="/ws",
    tags=["WebSocket"]
)

# Mount new conversation WebSocket routes
app.include_router(
    conversation_websocket_router, 
    prefix="/ws",
    tags=["Real-time Conversation"]
)

# Mount admin WebSocket routes
app.include_router(
    admin_websocket_router, 
    prefix="/ws",
    tags=["Admin WebSocket Chat"]
)

# Add request logging middleware to the created app
@app.middleware("http")
async def log_requests_external(request: Request, call_next):
    # Generate request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    # Log request
    start_time = time.time()
    print(f"\nREQUEST: {request.method} {request.url}")
    print(f"   Client: {request.client}")
    
    # Process request
    response = await call_next(request)
    
    # Log response
    process_time = time.time() - start_time
    print(f"RESPONSE: {response.status_code} - {process_time:.3f}s\n")
    
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = str(process_time)
    
    return response

# Add a simple WebSocket test endpoint directly in main
@app.websocket("/ws/test")
async def websocket_test_simple(websocket: WebSocket):
    print("\nWebSocket connection attempt...")
    try:
        await websocket.accept()
        print("WebSocket connected!")
        
        import json
        await websocket.send_text(json.dumps({
            "type": "welcome",
            "message": "Connected to AI Ecommerce WebSocket!"
        }))
        print("Welcome message sent")
        
        while True:
            data = await websocket.receive_text()
            print(f"Received: {data}")
            
            response = json.dumps({
                "type": "echo",
                "original": data,
                "response": f"AI Echo: {data}",
                "timestamp": time.time()
            })
            
            await websocket.send_text(response)
            print(f"Sent: {response}")
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        print("WebSocket disconnected\n")

# Root endpoints

@app.get("/")
async def root():
    """
    Root endpoint - Health check
    """
    print("ROOT ENDPOINT HIT")
    return {
        "message": "AI Ecommerce Service is running",
        "version": "1.0.0",
        "status": "healthy",
        "docs_url": "/docs" if settings.DEBUG else None
    }

@app.get("/test")
async def test_endpoint():
    """
    Simple test endpoint
    """
    print("TEST ENDPOINT HIT")
    return {"message": "AI Ecommerce service test endpoint working!", "timestamp": time.time()}

@app.get("/test/laravel")
async def test_laravel_connection():
    """
    Test Laravel API connection
    """
    print("TESTING LARAVEL CONNECTION")
    
    try:
        from app.services.laravel_integration import laravel_client
        
        # Test basic connection
        is_connected = await laravel_client.verify_connection()
        
        # Get connection stats
        stats = await laravel_client.get_connection_stats()
        
        return {
            "status": "success" if is_connected else "failed", 
            "connected": is_connected,
            "laravel_url": settings.LARAVEL_BASE_URL,
            "stats": stats,
            "timestamp": time.time()
        }
        
    except Exception as e:
        print(f"Laravel connection error: {e}")
        return {
            "status": "error",
            "connected": False,
            "error": str(e),
            "laravel_url": settings.LARAVEL_BASE_URL,
            "timestamp": time.time()
        }

@app.get("/test/sanctum")
async def test_sanctum_authentication():
    """
    Test Laravel Sanctum authentication
    """
    print("TESTING SANCTUM AUTHENTICATION")
    
    try:
        from app.api.deps import get_current_user
        from fastapi import Request
        
        return {
            "status": "success",
            "message": "Sanctum authentication endpoint ready",
            "instructions": {
                "1": "Get Sanctum token from Laravel: POST /api/auth/login",
                "2": "Use token in header: Authorization: Bearer {token_id}|{token}",
                "3": "Call endpoint: GET /test/sanctum/verify with token header",
                "note": "Sanctum tokens format: {token_id}|{plaintext_token}"
            },
            "laravel_url": settings.LARAVEL_BASE_URL,
            "timestamp": time.time()
        }
        
    except Exception as e:
        print(f"Sanctum test setup error: {e}")
        return {
            "status": "error",
            "error": str(e),
            "timestamp": time.time()
        }

@app.get("/test/sanctum/verify")
async def test_sanctum_token_verification(authorization: Optional[str] = Header(None)):
    """
    Test Sanctum token verification
    """
    print("TESTING SANCTUM TOKEN VERIFICATION")
    
    try:
        from app.core.auth import auth_service
        
        if not authorization or not authorization.startswith("Bearer "):
            return {
                "status": "error",
                "error": "No Authorization header provided",
                "expected_format": "Authorization: Bearer {token_id}|{token}",
                "timestamp": time.time()
            }
        
        token = authorization[7:]  # Remove "Bearer " prefix
        
        # Test Sanctum token validation
        token_data = await auth_service.authenticate_user(token, verify_with_laravel=True)
        
        return {
            "status": "success",
            "message": "Sanctum token validated successfully",
            "user_data": {
                "user_id": token_data.user_id,
                "email": token_data.email,
                "role": token_data.role.value,
                "laravel_user_id": token_data.laravel_user_id
            },
            "token_info": {
                "is_sanctum": auth_service.is_sanctum_token(token),
                "is_jwt": auth_service.is_jwt_token(token)
            },
            "timestamp": time.time()
        }
        
    except Exception as e:
        print(f"Sanctum verification error: {e}")
        return {
            "status": "error",
            "error": str(e),
            "token_provided": bool(authorization),
            "timestamp": time.time()
        }

@app.get("/test/laravel/products")
async def test_laravel_products():
    """
    Test Laravel products API
    """
    print("TESTING LARAVEL PRODUCTS API")
    
    try:
        from app.services.laravel_integration import laravel_client
        
        # Test getting products
        products = await laravel_client.get_products(limit=5)
        
        return {
            "status": "success",
            "products": products,
            "count": len(products.get("data", [])) if isinstance(products, dict) else len(products),
            "timestamp": time.time()
        }
        
    except Exception as e:
        print(f"Laravel products API error: {e}")
        return {
            "status": "error",
            "error": str(e),
            "timestamp": time.time()
        }

@app.get("/health")
async def health_check():
    """
    Redirect to new health check endpoint
    """
    from app.services.health_service import health_service
    return await health_service.get_basic_health()

@app.get("/info")
async def get_service_info():
    """
    Get service information and configuration
    """
    return {
        "service": "AI Ecommerce Service",
        "version": "1.0.0",
        "description": "AI-powered ecommerce extension with chat and business intelligence",
        "features": [
            "Real-time AI chat assistant",
            "Product recommendations",
            "Business intelligence",
            "Voice assistant support",
            "Laravel integration",
            "WebSocket communication"
        ],
        "apis": {
            "rest_api": "/api/v1/",
            "websocket": "/ws/",
            "documentation": "/docs" if settings.DEBUG else None
        },
        "configuration": {
            "environment": settings.ENVIRONMENT,
            "debug": settings.DEBUG,
            "ai_model": settings.OPENAI_MODEL,
            "max_websocket_connections": settings.MAX_WEBSOCKET_CONNECTIONS,
            "supported_features": {
                "chat": True,
                "recommendations": True,
                "business_intelligence": True,
                "voice_assistant": True,
                "multi_language": False,  # Future feature
                "real_time_analytics": True
            }
        }
    }

@app.get("/metrics")
async def get_service_metrics():
    """
    Get service metrics for monitoring
    """
    try:
        # WebSocket metrics
        ws_stats = websocket_manager.get_connection_stats()
        
        # Database connection metrics would go here
        # AI usage metrics would go here
        
        return {
            "websocket": ws_stats,
            "requests": {
                "total": 0,  # Would track actual request counts
                "errors": 0,
                "average_response_time": 0.0
            },
            "ai": {
                "total_requests": 0,  # Would track AI requests
                "average_processing_time": 0.0,
                "total_tokens_used": 0
            },
            "database": {
                "mongodb_queries": 0,
                "neo4j_queries": 0,
                "average_query_time": 0.0
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}")
        return {"error": "Failed to retrieve metrics"}

# Development server runner
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
        workers=1 if settings.DEBUG else settings.WORKERS
    )