"""
Business AI API Endpoints

Exclusive API endpoints for business owners using the Flutter mobile app.
These endpoints provide full business analytics and administrative AI capabilities.
"""

import logging
import base64
import json
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, Header, Request
from pydantic import BaseModel, ValidationError

from app.services.business_ai_service import business_ai_service
from app.services.voice_service import voice_business_ai, voice_service
from app.services.business_dashboard import business_dashboard_service
from app.services.predictive_analytics import predictive_analytics_service
from app.core.auth import get_current_user_id, verify_admin_access
from app.models.conversation import MessageResponse

router = APIRouter(prefix="/business-ai", tags=["Business AI"])
logger = logging.getLogger(__name__)

class BusinessQueryRequest(BaseModel):
    """Request model for business AI queries"""
    message: str
    conversation_id: Optional[str] = None

class VoiceQueryRequest(BaseModel):
    """Request model for voice queries from Flutter app"""
    message: str
    conversation_id: Optional[str] = None
    voice_session_id: Optional[str] = None
    voice_enabled: bool = False
    voice_id: Optional[str] = None

class TextOnlyQueryRequest(BaseModel):
    """Request model for text-only business queries"""
    message: str
    conversation_id: Optional[str] = None

@router.post("/text-query")
async def process_text_business_query(
    request: TextOnlyQueryRequest,
    authorization: str = Header(None)
):
    """
    Process text-only business intelligence query with admin authentication
    
    This endpoint provides real business analytics without voice synthesis.
    Faster response times for text-based interactions.
    """
    try:
        # Extract token from Authorization header
        if not authorization or not authorization.startswith('Bearer '):
            raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
        
        admin_token = authorization.replace('Bearer ', '')
        user_id = "admin_user"  # We'll extract this from token validation later
        
        # Process business query with real data using admin token
        response = await business_ai_service.process_business_query(
            owner_id=user_id,
            message=request.message,
            conversation_id=request.conversation_id,
            admin_token=admin_token
        )
        
        return {
            "success": True,
            "response": response.content,
            "processing_time": response.processing_time,
            "function_calls": [call.dict() for call in response.function_calls] if response.function_calls else [],
            "voice_enabled": False,
            "message_id": response.message_id,
            "conversation_id": response.conversation_id,  # Return conversation_id from response (might be generated)
            "timestamp": response.timestamp.isoformat() if response.timestamp else None,
            "user_intent": response.user_intent,
            "tokens_used": response.tokens_used
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Text business query failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process business query: {str(e)}"
        )

@router.post("/voice-query")
async def process_voice_business_query(
    raw_request: Request,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Process voice-enabled business intelligence query for Flutter mobile app (no auth for testing)
    
    This endpoint provides real business analytics with optional voice synthesis.
    Includes usage tracking and quota management for ElevenLabs.
    
    IMPORTANT: This endpoint expects JSON with text message, NOT binary audio data.
    For audio processing, use /api/v1/voice/audio-to-text endpoint instead.
    """
    try:
        # Check content type and validate request format
        content_type = raw_request.headers.get("content-type", "")
        
        # Handle different content types
        if "multipart/form-data" in content_type:
            # Client sent audio data to wrong endpoint
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid request format",
                    "message": "This endpoint expects JSON with text message, not audio data",
                    "correct_endpoint": "/api/v1/voice/audio-to-text",
                    "expected_format": {
                        "message": "Your business question as text",
                        "voice_enabled": True,
                        "voice_id": "optional_voice_id"
                    }
                }
            )
        
        # Try to parse JSON request body safely
        try:
            request_body = await raw_request.body()
            
            # Check if request body contains binary data
            try:
                request_text = request_body.decode('utf-8')
            except UnicodeDecodeError:
                # Binary data detected in request body
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Binary data detected in request body",
                        "message": "This endpoint expects JSON with text message, not binary audio data",
                        "correct_endpoint": "/api/v1/voice/audio-to-text",
                        "instructions": "Send audio files to /api/v1/voice/audio-to-text using multipart/form-data"
                    }
                )
            
            # Parse JSON safely
            try:
                request_data = json.loads(request_text)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Invalid JSON format",
                        "message": "Request body must be valid JSON",
                        "expected_format": {
                            "message": "Your business question as text",
                            "voice_enabled": False,
                            "voice_id": "optional"
                        }
                    }
                )
            
            # Validate required fields
            if "message" not in request_data:
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Missing required field",
                        "message": "Request must include 'message' field with text query",
                        "received_fields": list(request_data.keys())
                    }
                )
            
            # Create validated request object
            try:
                request = VoiceQueryRequest(**request_data)
            except ValidationError as ve:
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Request validation failed",
                        "validation_errors": str(ve),
                        "expected_format": {
                            "message": "string (required)",
                            "voice_enabled": "boolean (optional, default: false)",
                            "voice_id": "string (optional)",
                            "conversation_id": "string (optional)"
                        }
                    }
                )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Request parsing error: {str(e)}")
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Request parsing failed",
                    "message": "Could not parse request body",
                    "hint": "Ensure you're sending valid JSON, not binary data"
                }
            )
        
        # Verify admin/owner access
        # await verify_admin_access(user_id)  # Commented out for testing
        
        # Process voice business query with real data
        result = await voice_business_ai.process_voice_query(
            user_id=user_id,
            text_query=request.message,
            voice_enabled=request.voice_enabled,
            voice_id=request.voice_id
        )
        
        # Clean response data to ensure JSON serializability
        def clean_response_data(data):
            """Recursively clean response data to ensure JSON serializability"""
            if isinstance(data, dict):
                return {k: clean_response_data(v) for k, v in data.items()}
            elif isinstance(data, list):
                return [clean_response_data(item) for item in data]
            elif isinstance(data, bytes):
                return base64.b64encode(data).decode('utf-8')
            elif hasattr(data, 'dict'):
                return clean_response_data(data.dict())
            elif hasattr(data, '__dict__'):
                return clean_response_data(data.__dict__)
            elif data is None:
                return None
            else:
                try:
                    # Ensure it's JSON serializable
                    import json
                    json.dumps(data)
                    return data
                except (TypeError, ValueError):
                    return str(data)
        
        # Build clean response
        raw_response = {
            "success": True,
            "response": str(result.get("text_response", "")),
            "voice_response": result.get("voice_response"),
            "voice_error": str(result.get("voice_error", "")) if result.get("voice_error") else None,
            "processing_time": float(result.get("processing_time", 0.0)),
            "user_intent": str(result.get("user_intent", "")) if result.get("user_intent") else None,
            "function_calls": result.get("function_calls", []),
            "quota_info": result.get("quota_info", {}),
            "voice_enabled": bool(result.get("voice_enabled", False))
        }
        
        # Clean the entire response to ensure no binary data
        return clean_response_data(raw_response)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice business query failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process voice business query: {str(e)}"
        )

@router.get("/capabilities")
async def get_business_ai_capabilities(
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get available business AI capabilities and functions (no auth for testing)
    
    Returns a list of what the business AI can help with.
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        capabilities = {
            "analytics": [
                "Sales trends and revenue analysis",
                "Inventory management and stock levels",
                "Customer segmentation and behavior",
                "Business performance metrics and KPIs",
                "Product performance and profitability"
            ],
            "forecasting": [
                "Sales forecasting and projections",
                "Customer growth predictions", 
                "Inventory demand planning",
                "Seasonal trend analysis"
            ],
            "recommendations": [
                "Inventory reorder suggestions",
                "Marketing strategy recommendations",
                "Customer retention strategies",
                "Pricing optimization insights",
                "Business growth opportunities"
            ],
            "voice_queries": [
                "What are my sales this month?",
                "Which products need restocking?",
                "How many customers do I have?",
                "Show me my top performing products",
                "Give me a sales forecast for next month"
            ]
        }
        
        return {
            "business_ai_capabilities": capabilities,
            "access_level": "full_admin",
            "data_sources": ["sales", "inventory", "customers", "analytics"],
            "supported_formats": ["text", "voice", "charts", "reports"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get capabilities: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve capabilities"
        )

@router.get("/voice-quota")
async def get_voice_quota(
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get current voice usage quota and limits (no auth for testing)
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        quota = await voice_service.get_user_quota(user_id)
        
        return {
            "quota": quota.dict(),
            "tier_limits": voice_service.tier_limits,
            "upgrade_needed": quota.is_quota_exceeded,
            "usage_percentage": {
                "characters": round((quota.characters_used / (quota.characters_used + quota.characters_remaining)) * 100, 1) if (quota.characters_used + quota.characters_remaining) > 0 else 0,
                "minutes": round((quota.minutes_used / (quota.minutes_used + quota.minutes_remaining)) * 100, 1) if (quota.minutes_used + quota.minutes_remaining) > 0 else 0
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get voice quota: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve voice quota"
        )

@router.get("/available-voices")
async def get_available_voices(
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get available ElevenLabs voices for business AI (no auth for testing)
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        voices = await voice_service.get_available_voices()
        
        return {
            "voices": voices.get("voices", []),
            "default_voice_id": voice_service.default_voice_id,
            "recommended_for_business": [
                {
                    "voice_id": "21m00Tcm4TlvDq8ikWAM",
                    "name": "Rachel",
                    "description": "Professional, clear American female voice - ideal for business reports"
                },
                {
                    "voice_id": "pNInz6obpgDQGcFmaJgB",
                    "name": "Adam", 
                    "description": "Authoritative male voice - perfect for financial data and analytics"
                }
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get available voices: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve available voices"
        )

@router.post("/upgrade-voice-plan")
async def upgrade_voice_plan(
    tier: str,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Upgrade voice plan (called from website after payment) - no auth for testing
    
    Available tiers: starter, creator, pro
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        valid_tiers = ["starter", "creator", "pro"]
        if tier not in valid_tiers:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid tier. Must be one of: {valid_tiers}"
            )
        
        success = await voice_service.upgrade_user_subscription(user_id, tier)
        
        if success:
            updated_quota = await voice_service.get_user_quota(user_id)
            return {
                "success": True,
                "message": f"Successfully upgraded to {tier} plan",
                "new_quota": updated_quota.dict(),
                "tier_benefits": voice_service.tier_limits[tier]
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to upgrade subscription"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upgrade voice plan: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to upgrade voice plan"
        )

@router.get("/conversations/{conversation_id}/history")
async def get_conversation_history(
    conversation_id: str,
    authorization: str = Header(None)
):
    """
    Get conversation history for a specific conversation ID
    """
    try:
        # Extract token from Authorization header
        if not authorization or not authorization.startswith('Bearer '):
            raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
        
        admin_token = authorization.replace('Bearer ', '')
        user_id = "admin_user"  # We'll extract this from token validation later
        
        # Get conversation history from database
        from app.database.mongodb import get_mongodb
        db = await get_mongodb()
        
        conversation = await db.conversations.find_one(
            {"conversation_id": conversation_id}
        )
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = conversation.get("messages", [])
        
        return {
            "success": True,
            "conversation_id": conversation_id,
            "message_count": len(messages),
            "messages": messages,
            "created_at": conversation.get("created_at"),
            "updated_at": conversation.get("updated_at")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get conversation history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get conversation history: {str(e)}"
        )

@router.get("/health")
async def business_ai_health_check():
    """
    Health check for business AI service including voice capabilities
    """
    try:
        # Test business AI service availability  
        start_time = datetime.now()
        test_response = await business_ai_service.process_business_query(
            owner_id="health_check",
            message="System health check",
            conversation_id="health_check"
        )
        ai_response_time = (datetime.now() - start_time).total_seconds()
        
        # Test voice service
        voices = await voice_service.get_available_voices()
        voice_service_healthy = len(voices.get("voices", [])) > 0
        
        return {
            "status": "healthy",
            "business_ai_service": "operational",
            "voice_service": "operational" if voice_service_healthy else "limited",
            "analytics_access": "available",
            "ai_response_time": ai_response_time,
            "elevenlabs_api": "configured" if voice_service.api_key else "not_configured",
            "voice_features": "available" if voice_service_healthy else "limited"
        }
        
    except Exception as e:
        logger.error(f"Business AI health check failed: {str(e)}")
        return {
            "status": "degraded",
            "business_ai_service": "limited",
            "voice_service": "error",
            "error": str(e)
        }

# NEW ENHANCED BUSINESS ENDPOINTS

@router.get("/dashboard/realtime")
async def get_realtime_dashboard(
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get comprehensive real-time business dashboard (no auth for testing)
    
    Provides:
    - Sales overview with trends
    - Inventory alerts
    - Customer metrics
    - Performance KPIs
    - Recent activity
    - Business health score
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        dashboard_data = await business_dashboard_service.get_realtime_dashboard(user_id)
        
        return {
            "success": True,
            "dashboard": dashboard_data,
            "generated_at": dashboard_data.get("last_updated")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Realtime dashboard failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get realtime dashboard: {str(e)}"
        )

@router.get("/analytics/sales-forecast")
async def get_sales_forecast(
    days_ahead: int = 30,
    include_seasonality: bool = True,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get advanced sales forecasting using machine learning (no auth for testing)
    
    Features:
    - Multiple ML models (Linear Regression, Random Forest)
    - Seasonal trend analysis
    - Confidence intervals
    - Data quality assessment
    - Actionable recommendations
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        forecast_data = await predictive_analytics_service.predict_sales_forecast(
            days_ahead=days_ahead,
            include_seasonality=include_seasonality
        )
        
        return {
            "success": True,
            "forecast": forecast_data,
            "parameters": {
                "days_ahead": days_ahead,
                "include_seasonality": include_seasonality
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sales forecast failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate sales forecast: {str(e)}"
        )

@router.get("/analytics/customer-churn")
async def get_customer_churn_analysis(
    customer_id: Optional[str] = None,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get customer churn prediction and risk analysis (no auth for testing)
    
    Features:
    - Individual customer churn probability
    - Risk factor identification
    - Retention recommendations
    - At-risk customer list
    - Churn prevention strategies
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        churn_data = await predictive_analytics_service.predict_customer_churn(customer_id)
        
        return {
            "success": True,
            "churn_analysis": churn_data,
            "analyzed_customer": customer_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Customer churn analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to analyze customer churn: {str(e)}"
        )

@router.get("/analytics/inventory-prediction")
async def get_inventory_predictions(
    product_id: Optional[str] = None,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get inventory needs prediction and reorder recommendations (no auth for testing)
    
    Features:
    - Demand forecasting
    - Optimal reorder points
    - Stockout predictions
    - Urgency-based prioritization
    - Automated reorder suggestions
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        inventory_data = await predictive_analytics_service.predict_inventory_needs(product_id)
        
        return {
            "success": True,
            "inventory_predictions": inventory_data,
            "analyzed_product": product_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Inventory prediction failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to predict inventory needs: {str(e)}"
        )

@router.get("/analytics/seasonal-trends")
async def get_seasonal_trends(
    category: Optional[str] = None,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get seasonal trend analysis and predictions
    
    Features:
    - Historical seasonal patterns
    - Next season predictions
    - Peak season identification
    - Category-specific trends
    - Seasonal marketing recommendations
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        seasonal_data = await predictive_analytics_service.predict_seasonal_trends(category)
        
        return {
            "success": True,
            "seasonal_trends": seasonal_data,
            "analyzed_category": category
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Seasonal trends analysis failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to analyze seasonal trends: {str(e)}"
        )

class BusinessInsightRequest(BaseModel):
    """Request model for business insight queries"""
    query_type: str  # "dashboard", "forecast", "churn", "inventory", "seasonal"
    parameters: dict = {}
    include_recommendations: bool = True

@router.post("/insights/comprehensive")
async def get_comprehensive_insights(
    request: BusinessInsightRequest,
    user_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get comprehensive business insights based on query type
    
    Unified endpoint for all business intelligence queries
    """
    try:
        # await verify_admin_access(user_id)  # Commented out for testing
        
        if request.query_type == "dashboard":
            insights = await business_dashboard_service.get_realtime_dashboard(user_id)
        elif request.query_type == "forecast":
            insights = await predictive_analytics_service.predict_sales_forecast(
                days_ahead=request.parameters.get("days_ahead", 30),
                include_seasonality=request.parameters.get("include_seasonality", True)
            )
        elif request.query_type == "churn":
            insights = await predictive_analytics_service.predict_customer_churn(
                customer_id=request.parameters.get("customer_id")
            )
        elif request.query_type == "inventory":
            insights = await predictive_analytics_service.predict_inventory_needs(
                product_id=request.parameters.get("product_id")
            )
        elif request.query_type == "seasonal":
            insights = await predictive_analytics_service.predict_seasonal_trends(
                category=request.parameters.get("category")
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown query type: {request.query_type}"
            )
        
        return {
            "success": True,
            "query_type": request.query_type,
            "insights": insights,
            "include_recommendations": request.include_recommendations
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Comprehensive insights failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get comprehensive insights: {str(e)}"
        )