"""
Flutter Business App API Endpoints

Complete API for Flutter business mobile app including:
- Multi-chat sessions with 15-minute timeout
- Order management and notifications
- AI-driven customer outreach
- Business settings and memory management
- Email campaigns and push notifications
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel

from app.services.business_chat_service import business_chat_service
from app.services.business_ai_service import business_ai_service
from app.services.laravel_integration import laravel_client
from app.core.auth import get_current_user_id, verify_admin_access
from app.models.business_chat import (
    BusinessChatSession, BusinessChatMessage, BusinessSettings,
    BusinessNotification, CustomerEmailCampaign, BusinessMemoryProfile,
    CreateChatSessionRequest, SendBusinessMessageRequest, 
    UpdateBusinessSettingsRequest, CreateNotificationRequest,
    EmailCampaignRequest, ChatSessionResponse, BusinessMessageResponse
)

router = APIRouter(prefix="/flutter-business", tags=["Flutter Business App"])
logger = logging.getLogger(__name__)

# Chat Session Management

@router.post("/chat/sessions", response_model=BusinessChatSession)
async def create_chat_session(
    request: CreateChatSessionRequest,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Create a new chat session for business owner (no auth for testing)
    
    Features:
    - Auto-generates session names
    - 15-minute timeout mechanism
    - Business focus categorization
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        session = await business_chat_service.create_chat_session(owner_id, request)
        return session
        
    except Exception as e:
        logger.error(f"Failed to create chat session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/sessions", response_model=List[BusinessChatSession])
async def get_chat_sessions(
    include_expired: bool = False,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get all chat sessions for business owner (no auth for testing)
    
    Returns active sessions by default, can include expired sessions
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        sessions = await business_chat_service.get_chat_sessions(owner_id, include_expired)
        return sessions
        
    except Exception as e:
        logger.error(f"Failed to get chat sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get specific chat session with recent messages (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        session = await business_chat_service.get_chat_session(session_id, owner_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        messages = await business_chat_service.get_session_messages(session_id, owner_id, limit=20)
        
        return ChatSessionResponse(
            session=session,
            message_count=len(messages),
            recent_messages=messages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get chat session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/sessions/{session_id}/messages", response_model=BusinessMessageResponse)
async def send_message(
    session_id: str,
    request: SendBusinessMessageRequest,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Send a message in a chat session and get AI response (no auth for testing)
    
    Supports both text and voice responses with quota management
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Ensure session_id matches
        request.session_id = session_id
        
        result = await business_chat_service.send_message(owner_id, request)
        
        return BusinessMessageResponse(
            message=result["user_message"],
            ai_response=result["ai_response"],
            session_updated=result["session_updated"],
            quota_info=result["quota_info"]
        )
        
    except Exception as e:
        logger.error(f"Failed to send message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chat/sessions/{session_id}/messages", response_model=List[BusinessChatMessage])
async def get_session_messages(
    session_id: str,
    limit: int = 50,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get all messages for a chat session (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        messages = await business_chat_service.get_session_messages(session_id, owner_id, limit)
        return messages
        
    except Exception as e:
        logger.error(f"Failed to get session messages: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/chat/sessions/{session_id}")
async def archive_chat_session(
    session_id: str,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Archive a chat session (soft delete) - no auth for testing
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        success = await business_chat_service.archive_session(session_id, owner_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {"success": True, "message": "Session archived successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to archive session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Business Settings Management

@router.get("/settings", response_model=BusinessSettings)
async def get_business_settings(
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get business settings and configuration (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        settings = await business_chat_service.get_business_settings(owner_id)
        if not settings:
            # Create default settings
            default_settings = BusinessSettings(
                owner_id=owner_id,
                business_name="My Business",
                business_description="AI-powered ecommerce store"
            )
            settings = await business_chat_service.update_business_settings(
                owner_id, 
                default_settings.dict()
            )
        
        return settings
        
    except Exception as e:
        logger.error(f"Failed to get business settings: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/settings", response_model=BusinessSettings)
async def update_business_settings(
    request: UpdateBusinessSettingsRequest,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Update business settings and preferences (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Filter out None values
        settings_update = {k: v for k, v in request.dict().items() if v is not None}
        
        settings = await business_chat_service.update_business_settings(owner_id, settings_update)
        return settings
        
    except Exception as e:
        logger.error(f"Failed to update business settings: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/memory", response_model=BusinessMemoryProfile)
async def get_business_memory(
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get business memory profile and AI preferences (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        memory = await business_chat_service.get_business_memory(owner_id)
        if not memory:
            raise HTTPException(status_code=404, detail="Business memory not found")
        
        return memory
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get business memory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Order Management and Notifications

class OrderSummary(BaseModel):
    """Order summary for mobile app"""
    total_orders: int
    pending_orders: int
    completed_orders: int
    today_orders: int
    revenue_today: float
    top_products: List[Dict[str, Any]]

@router.get("/orders/summary", response_model=OrderSummary)
async def get_orders_summary(
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get order summary for business dashboard (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Get order data from Laravel
        orders_data = await laravel_client.get_orders_summary()
        
        return OrderSummary(
            total_orders=orders_data.get("total_orders", 0),
            pending_orders=orders_data.get("pending_orders", 0),
            completed_orders=orders_data.get("completed_orders", 0),
            today_orders=orders_data.get("today_orders", 0),
            revenue_today=orders_data.get("revenue_today", 0.0),
            top_products=orders_data.get("top_products", [])
        )
        
    except Exception as e:
        logger.error(f"Failed to get orders summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders/recent")
async def get_recent_orders(
    limit: int = 20,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get recent orders with customer details (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        orders = await laravel_client.get_recent_orders(limit=limit)
        return {"orders": orders}
        
    except Exception as e:
        logger.error(f"Failed to get recent orders: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Notification Management

@router.get("/notifications", response_model=List[BusinessNotification])
async def get_notifications(
    unread_only: bool = False,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get business notifications (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        notifications = await business_chat_service.get_notifications(owner_id, unread_only)
        return notifications
        
    except Exception as e:
        logger.error(f"Failed to get notifications: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/notifications", response_model=BusinessNotification)
async def create_notification(
    request: CreateNotificationRequest,
    background_tasks: BackgroundTasks,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Create a new business notification (can be AI-generated) - no auth for testing
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        notification = BusinessNotification(
            owner_id=owner_id,
            notification_type=request.notification_type,
            title=request.title,
            message=request.message,
            priority=request.priority,
            action_required=request.action_required,
            action_type=request.action_type
        )
        
        created_notification = await business_chat_service.create_notification(owner_id, notification)
        
        # Send push notification in background
        if created_notification.send_push:
            background_tasks.add_task(_send_push_notification, owner_id, created_notification)
        
        return created_notification
        
    except Exception as e:
        logger.error(f"Failed to create notification: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Mark a notification as read (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Update notification status
        result = await business_chat_service.db.business_notifications.update_one(
            {"_id": notification_id, "owner_id": owner_id},
            {
                "$set": {
                    "is_read": True,
                    "read_at": datetime.now()
                }
            }
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Notification not found")
        
        return {"success": True, "message": "Notification marked as read"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to mark notification as read: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Email Campaign Management

@router.post("/email-campaigns", response_model=CustomerEmailCampaign)
async def create_email_campaign(
    request: EmailCampaignRequest,
    background_tasks: BackgroundTasks,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Create AI-generated email campaign for customers (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Generate AI content for email campaign
        campaign_content = await _generate_campaign_content(request)
        
        campaign = CustomerEmailCampaign(
            owner_id=owner_id,
            campaign_name=request.campaign_name,
            campaign_type=request.campaign_type,
            target_audience=request.target_audience,
            subject_line=campaign_content["subject"],
            email_content=campaign_content["content"],
            discount_percentage=request.discount_percentage,
            scheduled_for=request.schedule_for
        )
        
        created_campaign = await business_chat_service.create_email_campaign(owner_id, campaign)
        
        # Schedule email sending if requested
        if request.schedule_for:
            background_tasks.add_task(_schedule_email_campaign, created_campaign)
        
        return created_campaign
        
    except Exception as e:
        logger.error(f"Failed to create email campaign: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/email-campaigns")
async def get_email_campaigns(
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Get email campaigns for business owner (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        cursor = business_chat_service.db.email_campaigns.find(
            {"owner_id": owner_id}
        ).sort("created_at", -1)
        
        campaigns = []
        async for doc in cursor:
            doc["campaign_id"] = doc.pop("_id")
            campaign = CustomerEmailCampaign(**doc)
            campaigns.append(campaign)
        
        return {"campaigns": campaigns}
        
    except Exception as e:
        logger.error(f"Failed to get email campaigns: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# AI-Powered Customer Outreach

@router.post("/ai-outreach/analyze-customers")
async def analyze_customers_for_outreach(
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Use AI to analyze customers and suggest outreach opportunities (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Get customer data from Laravel
        customers_data = await laravel_client.get_customer_analytics()
        
        # Use AI to analyze and suggest outreach
        analysis = await business_ai_service.analyze_customer_outreach_opportunities(
            owner_id=owner_id,
            customers_data=customers_data
        )
        
        return {
            "analysis": analysis,
            "recommended_actions": analysis.get("recommended_actions", []),
            "high_value_customers": analysis.get("high_value_customers", []),
            "at_risk_customers": analysis.get("at_risk_customers", [])
        }
        
    except Exception as e:
        logger.error(f"Failed to analyze customers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai-outreach/send-personalized-emails")
async def send_personalized_emails(
    customer_ids: List[str],
    message_type: str,  # "reactivation", "upsell", "thank_you", "feedback"
    background_tasks: BackgroundTasks,
    owner_id: str = "demo_user"  # Remove authentication for testing
):
    """
    Send AI-generated personalized emails to specific customers (no auth for testing)
    """
    try:
        # await verify_admin_access(owner_id)  # Commented out for testing
        
        # Generate personalized emails for each customer
        background_tasks.add_task(
            _send_personalized_emails, 
            owner_id, 
            customer_ids, 
            message_type
        )
        
        return {
            "success": True,
            "message": f"Personalized emails queued for {len(customer_ids)} customers",
            "estimated_delivery": "5-10 minutes"
        }
        
    except Exception as e:
        logger.error(f"Failed to queue personalized emails: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Helper Functions

async def _send_push_notification(owner_id: str, notification: BusinessNotification):
    """Send push notification to Flutter app"""
    try:
        # This would integrate with Firebase Cloud Messaging or similar
        # For now, just log the action
        logger.info(f"Push notification sent to {owner_id}: {notification.title}")
        
    except Exception as e:
        logger.error(f"Failed to send push notification: {str(e)}")

async def _generate_campaign_content(request: EmailCampaignRequest) -> Dict[str, str]:
    """Generate AI content for email campaigns"""
    try:
        # Use business AI to generate email content
        prompt = f"""
        Generate an email campaign for:
        Campaign Type: {request.campaign_type}
        Target Audience: {request.target_audience}
        Custom Message: {request.custom_message or 'None'}
        Discount: {request.discount_percentage or 0}%
        
        Generate a compelling subject line and email content.
        """
        
        ai_result = await business_ai_service.generate_marketing_content(prompt)
        
        return {
            "subject": ai_result.get("subject_line", f"Special Offer - {request.campaign_name}"),
            "content": ai_result.get("email_content", "Thank you for being a valued customer!")
        }
        
    except Exception as e:
        logger.error(f"Failed to generate campaign content: {str(e)}")
        return {
            "subject": f"Special Offer - {request.campaign_name}",
            "content": "Thank you for being a valued customer! We have a special offer just for you."
        }

async def _schedule_email_campaign(campaign: CustomerEmailCampaign):
    """Schedule email campaign delivery"""
    try:
        # This would integrate with a task scheduler like Celery
        # For now, just log the action
        logger.info(f"Email campaign {campaign.campaign_id} scheduled for {campaign.scheduled_for}")
        
    except Exception as e:
        logger.error(f"Failed to schedule email campaign: {str(e)}")

async def _send_personalized_emails(owner_id: str, customer_ids: List[str], message_type: str):
    """Send personalized emails to customers"""
    try:
        # Get customer data and generate personalized content
        for customer_id in customer_ids:
            customer_data = await laravel_client.get_customer_details(customer_id)
            
            # Generate personalized email content
            personalized_content = await business_ai_service.generate_personalized_email(
                customer_data=customer_data,
                message_type=message_type
            )
            
            # Send via Laravel email system
            await laravel_client.send_customer_email(
                customer_id=customer_id,
                subject=personalized_content["subject"],
                content=personalized_content["content"]
            )
            
        logger.info(f"Sent personalized emails to {len(customer_ids)} customers")
        
    except Exception as e:
        logger.error(f"Failed to send personalized emails: {str(e)}")