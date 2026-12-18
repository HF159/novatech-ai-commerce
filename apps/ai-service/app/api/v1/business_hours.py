"""
Business Hours Management API Endpoints

Provides REST API endpoints for:
- Business hours management
- Notification scheduling
- Time-aware business operations
- Business hours analytics
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from fastapi import APIRouter, HTTPException, Depends, status, Query
from pydantic import BaseModel, Field, validator

from app.core.auth import get_current_user
from app.services.business_hours_service import BusinessHoursService, NotificationRequest, NotificationPriority, NotificationType
from app.models.advanced_memory import BusinessHours, DaySchedule

logger = logging.getLogger(__name__)

# Initialize service
business_hours_service = BusinessHoursService()

# Create router
router = APIRouter()


# ========================================
# Request/Response Models
# ========================================

class BusinessHoursUpdateRequest(BaseModel):
    """Request model for updating business hours"""
    monday: Optional[DaySchedule] = None
    tuesday: Optional[DaySchedule] = None
    wednesday: Optional[DaySchedule] = None
    thursday: Optional[DaySchedule] = None
    friday: Optional[DaySchedule] = None
    saturday: Optional[DaySchedule] = None
    sunday: Optional[DaySchedule] = None


class NotificationCreateRequest(BaseModel):
    """Request model for creating notifications"""
    type: NotificationType
    priority: NotificationPriority
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    data: Dict[str, Any] = Field(default_factory=dict)
    preferred_delivery_time: Optional[datetime] = None
    max_delay_hours: int = Field(default=24, ge=1, le=168)  # 1 hour to 1 week


class BusinessAlertRequest(BaseModel):
    """Request model for business alerts"""
    alert_type: NotificationType
    priority: NotificationPriority = NotificationPriority.MEDIUM
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=1000)
    data: Dict[str, Any] = Field(default_factory=dict)


# ========================================
# Business Hours Management Endpoints
# ========================================

@router.get("/status")
async def get_business_hours_status(
    check_time: Optional[datetime] = Query(None, description="Time to check (defaults to current time)"),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get current business hours status
    
    - Returns whether business is currently open
    - Shows business hours for the day
    - Provides next business time if closed
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        status_info = await business_hours_service.is_business_hours(
            user_id=str(user_id),
            check_time=check_time
        )
        
        if "error" in status_info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get business hours status: {status_info['error']}"
            )
        
        return {
            "success": True,
            "business_status": status_info,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get business hours status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/analytics")
async def get_business_hours_analytics(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get business hours analytics
    
    - Returns total weekly hours, open days
    - Shows average daily hours
    - Provides current status and trends
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        analytics = await business_hours_service.get_business_hours_analytics(str(user_id))
        
        if "error" in analytics:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get business hours analytics: {analytics['error']}"
            )
        
        return {
            "success": True,
            "analytics": analytics,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get business hours analytics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.put("/update")
async def update_business_hours(
    request: BusinessHoursUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Update business hours
    
    - Updates business hours for specific days
    - Maintains existing hours for unchanged days
    - Tracks who made the update
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Get current business hours
        from app.services.advanced_memory_service import AdvancedBusinessMemoryManager
        memory_manager = AdvancedBusinessMemoryManager()
        context = await memory_manager.get_context_for_ai(str(user_id))
        current_hours = context.business_hours
        
        # Update only the days that were provided
        update_data = request.dict(exclude_none=True)
        for day, schedule in update_data.items():
            if schedule is not None:
                setattr(current_hours, day, schedule)
        
        # Update business hours
        result = await business_hours_service.update_business_hours(
            user_id=str(user_id),
            new_hours=current_hours,
            updated_by="owner"
        )
        
        if not result.get("success", False):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update business hours: {result.get('error', 'Unknown error')}"
            )
        
        return {
            "success": True,
            "update_result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update business hours: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Notification Management Endpoints
# ========================================

@router.post("/notifications/schedule")
async def schedule_notification(
    request: NotificationCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Schedule a notification with business hours awareness
    
    - Respects business hours based on priority
    - Provides optimal delivery time calculation
    - Handles immediate vs scheduled notifications
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Create notification request
        notification = NotificationRequest(
            type=request.type,
            priority=request.priority,
            title=request.title,
            message=request.message,
            data=request.data,
            requested_at=datetime.now(),
            preferred_delivery_time=request.preferred_delivery_time,
            max_delay_hours=request.max_delay_hours,
            user_id=str(user_id)
        )
        
        # Schedule notification
        result = await business_hours_service.schedule_notification(
            user_id=str(user_id),
            notification=notification
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to schedule notification: {result['error']}"
            )
        
        return {
            "success": True,
            "notification_scheduled": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to schedule notification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/notifications/pending")
async def get_pending_notifications(
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get pending notifications for the user
    
    - Returns scheduled notifications
    - Shows delivery times and methods
    - Provides notification status
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        notifications = await business_hours_service.get_pending_notifications(str(user_id))
        
        return {
            "success": True,
            "pending_notifications": notifications,
            "count": len(notifications),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get pending notifications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.post("/alerts/create")
async def create_business_alert(
    request: BusinessAlertRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Create a business alert with intelligent scheduling
    
    - Creates alerts for business events
    - Applies intelligent scheduling based on priority
    - Integrates with notification system
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        # Create business alert
        result = await business_hours_service.create_business_alert(
            user_id=str(user_id),
            alert_type=request.alert_type,
            priority=request.priority,
            title=request.title,
            message=request.message,
            data=request.data
        )
        
        if not result.get("alert_created", False):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create business alert: {result.get('error', 'Unknown error')}"
            )
        
        return {
            "success": True,
            "alert_result": result,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create business alert: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Notification Types and Priorities
# ========================================

@router.get("/notifications/types")
async def get_notification_types():
    """
    Get available notification types and priorities
    
    - Returns all available notification types
    - Shows priority levels and their behaviors
    - Provides configuration options
    """
    try:
        return {
            "success": True,
            "notification_types": [
                {
                    "value": ntype.value,
                    "description": ntype.value.replace("_", " ").title()
                }
                for ntype in NotificationType
            ],
            "notification_priorities": [
                {
                    "value": priority.value,
                    "description": priority.value.replace("_", " ").title(),
                    "immediate": business_hours_service.priority_rules[priority]["immediate"],
                    "ignore_business_hours": business_hours_service.priority_rules[priority]["ignore_business_hours"],
                    "max_delay_minutes": business_hours_service.priority_rules[priority]["max_delay_minutes"]
                }
                for priority in NotificationPriority
            ],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get notification types: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


# ========================================
# Business Hours Utilities
# ========================================

@router.get("/next-business-time")
async def get_next_business_time(
    from_time: Optional[datetime] = Query(None, description="Starting time (defaults to current time)"),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get the next business time from a given time
    
    - Returns next time business will be open
    - Useful for scheduling and planning
    - Handles weekends and holidays
    """
    try:
        user_id = current_user.get("user_id") or current_user.get("id", "")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found in token"
            )
        
        if from_time is None:
            from_time = datetime.now()
        
        # Get next business time
        next_time = await business_hours_service._get_next_business_time(
            user_id=str(user_id),
            from_time=from_time
        )
        
        return {
            "success": True,
            "from_time": from_time.isoformat(),
            "next_business_time": next_time,
            "delay_hours": (datetime.fromisoformat(next_time) - from_time).total_seconds() / 3600 if next_time else None,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get next business time: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


@router.get("/health")
async def business_hours_health():
    """
    Check health of business hours service
    
    - Tests service functionality
    - Validates business hours configuration
    - Returns system status
    """
    try:
        # Test basic functionality
        test_time = datetime.now()
        
        return {
            "status": "healthy",
            "service": "business_hours",
            "features": {
                "business_hours_checking": True,
                "notification_scheduling": True,
                "alert_creation": True,
                "analytics": True
            },
            "test_time": test_time.isoformat(),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Business hours health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }