"""
AI Actions API

REST API endpoints for managing AI-initiated actions including approval workflow,
execution, and monitoring.
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from app.models.ai_actions import (
    AIAction, ActionStatus, ActionType, ActionApprovalRequest,
    ActionStatusResponse, ActionPreviewResponse, SavedReport
)
from app.models.user import UserRole
from app.api.deps import require_user, get_mongodb
from app.services.ai_actions_service import ai_actions_service
from app.services.action_execution_service import action_execution_service

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.auth import TokenData


router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/pending", response_model=List[Dict[str, Any]])
async def get_pending_actions(
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get all pending actions for the owner
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get pending actions
        actions = await db.ai_actions.find({
            "owner_id": user.user_id,
            "status": ActionStatus.PENDING.value,
            "expires_at": {"$gte": datetime.now()}
        }).sort("created_at", -1).to_list(length=50)
        
        # Format response
        formatted_actions = []
        for action in actions:
            formatted_action = {
                "action_id": action["action_id"],
                "action_type": action["action_type"],
                "created_at": action["created_at"],
                "expires_at": action["expires_at"],
                "priority": action["priority"],
                "owner_request": action.get("owner_request"),
                "ai_suggestion": action.get("ai_suggestion"),
                "detected_mood": action.get("detected_mood"),
                "preview_generated": action.get("preview_generated", False)
            }
            formatted_actions.append(formatted_action)
        
        return formatted_actions
        
    except Exception as e:
        logger.error(f"Failed to get pending actions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve pending actions")


@router.get("/{action_id}/preview", response_model=ActionPreviewResponse)
async def get_action_preview(
    action_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get detailed preview of an action before approval
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get action
        action = await db.ai_actions.find_one({
            "action_id": action_id,
            "owner_id": user.user_id
        })
        
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")
        
        # Generate detailed preview if not already done
        if not action.get("preview_generated"):
            await action_execution_service.generate_detailed_preview(action_id)
            # Refresh action data
            action = await db.ai_actions.find_one({"action_id": action_id})
        
        # Get preview data
        preview_data = action.get("preview_data", {})
        ai_reasoning = action.get("ai_suggestion", "")
        
        # Enhance preview based on action type
        if action["action_type"] == ActionType.CREATE_COUPON.value:
            preview_data.update({
                "coupon_details": action["action_data"]["parameters"],
                "estimated_usage": "Based on similar coupons: 15-25% usage rate",
                "potential_revenue_impact": "Estimated 5-10% increase in orders"
            })
        
        elif action["action_type"] == ActionType.SEND_EMAIL.value:
            email_data = action["action_data"]
            preview_data.update({
                "email_subject": email_data["content"]["subject"],
                "email_body_preview": email_data["content"]["body"][:200] + "...",
                "target_audience": email_data["targeting"]["target_type"],
                "estimated_recipients": await _estimate_email_recipients(email_data["targeting"])
            })
        
        elif action["action_type"] == ActionType.GENERATE_REPORT.value:
            report_params = action["action_data"]["parameters"]
            preview_data.update({
                "report_type": report_params["report_type"],
                "date_range": report_params.get("date_range"),
                "estimated_processing_time": "30-60 seconds",
                "data_sources": ["Laravel Database", "AI Analytics"]
            })
        
        return ActionPreviewResponse(
            action_id=action_id,
            preview_type=action["action_type"],
            preview_data=preview_data,
            ai_reasoning=ai_reasoning,
            estimated_impact=preview_data.get("estimated_impact"),
            expires_at=action["expires_at"]
        )
        
    except Exception as e:
        logger.error(f"Failed to get action preview: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate preview")


@router.post("/{action_id}/approve", response_model=ActionStatusResponse)
async def approve_action(
    action_id: str,
    approval_request: ActionApprovalRequest,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Approve or reject an AI action
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get action
        action = await db.ai_actions.find_one({
            "action_id": action_id,
            "owner_id": user.user_id,
            "status": ActionStatus.PENDING.value
        })
        
        if not action:
            raise HTTPException(status_code=404, detail="Pending action not found")
        
        # Check if action has expired
        if action["expires_at"] < datetime.now():
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {"$set": {"status": ActionStatus.EXPIRED.value}}
            )
            raise HTTPException(status_code=400, detail="Action has expired")
        
        if approval_request.approved:
            # Approve and execute action
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {
                    "$set": {
                        "status": ActionStatus.APPROVED.value,
                        "approved_at": datetime.now(),
                        "approved_by": user.user_id
                    }
                }
            )
            
            # Execute action asynchronously
            execution_result = await action_execution_service.execute_action(action_id)
            
            return ActionStatusResponse(
                action_id=action_id,
                status=ActionStatus.COMPLETED if execution_result["success"] else ActionStatus.FAILED,
                execution_result=execution_result
            )
        
        else:
            # Reject action
            await db.ai_actions.update_one(
                {"action_id": action_id},
                {
                    "$set": {
                        "status": ActionStatus.REJECTED.value,
                        "approved_at": datetime.now(),
                        "approved_by": user.user_id,
                        "rejection_reason": approval_request.rejection_reason
                    }
                }
            )
            
            return ActionStatusResponse(
                action_id=action_id,
                status=ActionStatus.REJECTED
            )
        
    except Exception as e:
        logger.error(f"Failed to process action approval: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process approval")


@router.get("/history", response_model=List[Dict[str, Any]])
async def get_action_history(
    user: "TokenData" = Depends(require_user),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    action_type: Optional[ActionType] = Query(None),
    status: Optional[ActionStatus] = Query(None),
    db=Depends(get_mongodb)
):
    """
    Get action history for the owner
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Build query
        query = {"owner_id": user.user_id}
        if action_type:
            query["action_type"] = action_type.value
        if status:
            query["status"] = status.value
        
        # Get actions
        actions = await db.ai_actions.find(query).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        # Format response
        formatted_actions = []
        for action in actions:
            formatted_action = {
                "action_id": action["action_id"],
                "action_type": action["action_type"],
                "status": action["status"],
                "created_at": action["created_at"],
                "approved_at": action.get("approved_at"),
                "executed_at": action.get("executed_at"),
                "owner_request": action.get("owner_request"),
                "ai_suggestion": action.get("ai_suggestion"),
                "execution_result": action.get("execution_result")
            }
            formatted_actions.append(formatted_action)
        
        return formatted_actions
        
    except Exception as e:
        logger.error(f"Failed to get action history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve action history")


@router.get("/stats", response_model=Dict[str, Any])
async def get_action_stats(
    user: "TokenData" = Depends(require_user),
    days: int = Query(30, ge=1, le=365),
    db=Depends(get_mongodb)
):
    """
    Get action statistics for the owner
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Calculate date range
        start_date = datetime.now() - timedelta(days=days)
        
        # Aggregate action statistics
        pipeline = [
            {
                "$match": {
                    "owner_id": user.user_id,
                    "created_at": {"$gte": start_date}
                }
            },
            {
                "$group": {
                    "_id": None,
                    "total_actions": {"$sum": 1},
                    "approved_actions": {
                        "$sum": {"$cond": [{"$eq": ["$status", "approved"]}, 1, 0]}
                    },
                    "rejected_actions": {
                        "$sum": {"$cond": [{"$eq": ["$status", "rejected"]}, 1, 0]}
                    },
                    "pending_actions": {
                        "$sum": {"$cond": [{"$eq": ["$status", "pending"]}, 1, 0]}
                    },
                    "action_types": {"$push": "$action_type"}
                }
            }
        ]
        
        result = await db.ai_actions.aggregate(pipeline).to_list(length=1)
        
        if result:
            stats = result[0]
            
            # Calculate approval rate
            total = stats["total_actions"]
            approved = stats["approved_actions"]
            approval_rate = (approved / total * 100) if total > 0 else 0
            
            # Count action types
            action_type_counts = {}
            for action_type in stats["action_types"]:
                action_type_counts[action_type] = action_type_counts.get(action_type, 0) + 1
            
            return {
                "period_days": days,
                "total_actions": total,
                "approved_actions": approved,
                "rejected_actions": stats["rejected_actions"],
                "pending_actions": stats["pending_actions"],
                "approval_rate": round(approval_rate, 1),
                "action_type_distribution": action_type_counts
            }
        else:
            return {
                "period_days": days,
                "total_actions": 0,
                "approved_actions": 0,
                "rejected_actions": 0,
                "pending_actions": 0,
                "approval_rate": 0.0,
                "action_type_distribution": {}
            }
        
    except Exception as e:
        logger.error(f"Failed to get action stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve statistics")


@router.get("/reports", response_model=List[Dict[str, Any]])
async def get_saved_reports(
    user: "TokenData" = Depends(require_user),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    report_type: Optional[str] = Query(None),
    db=Depends(get_mongodb)
):
    """
    Get saved reports generated by AI
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Build query
        query = {"owner_id": user.user_id, "archived": False}
        if report_type:
            query["report_type"] = report_type
        
        # Get reports
        reports = await db.saved_reports.find(query).sort("created_at", -1).skip(offset).limit(limit).to_list(length=limit)
        
        # Format response
        formatted_reports = []
        for report in reports:
            formatted_report = {
                "report_id": report["report_id"],
                "title": report["title"],
                "report_type": report["report_type"],
                "created_at": report["created_at"],
                "conversation_context": report.get("conversation_context"),
                "tags": report.get("tags", []),
                "read_at": report.get("read_at"),
                "content_preview": report["content"][:200] + "..." if len(report["content"]) > 200 else report["content"]
            }
            formatted_reports.append(formatted_report)
        
        return formatted_reports
        
    except Exception as e:
        logger.error(f"Failed to get saved reports: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve reports")


@router.get("/reports/{report_id}", response_model=Dict[str, Any])
async def get_report_details(
    report_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get full details of a saved report
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get report
        report = await db.saved_reports.find_one({
            "report_id": report_id,
            "owner_id": user.user_id
        })
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Mark as read
        if not report.get("read_at"):
            await db.saved_reports.update_one(
                {"report_id": report_id},
                {"$set": {"read_at": datetime.now()}}
            )
        
        return {
            "report_id": report["report_id"],
            "title": report["title"],
            "content": report["content"],
            "data": report["data"],
            "report_type": report["report_type"],
            "created_at": report["created_at"],
            "conversation_context": report.get("conversation_context"),
            "tags": report.get("tags", []),
            "action_id": report.get("action_id")
        }
        
    except Exception as e:
        logger.error(f"Failed to get report details: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve report")


@router.delete("/reports/{report_id}")
async def archive_report(
    report_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Archive a saved report
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Archive report
        result = await db.saved_reports.update_one(
            {"report_id": report_id, "owner_id": user.user_id},
            {"$set": {"archived": True, "archived_at": datetime.now()}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return {"message": "Report archived successfully"}
        
    except Exception as e:
        logger.error(f"Failed to archive report: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to archive report")


# Helper functions

async def _estimate_email_recipients(targeting: Dict[str, Any]) -> int:
    """
    Estimate number of email recipients based on targeting
    """
    try:
        # This would call Laravel API to get actual counts
        # For now, return mock estimates
        target_type = targeting.get("target_type")
        
        estimates = {
            "all_customers": 1000,
            "recent_buyers": 150,
            "cart_abandoners": 75,
            "one_time_buyers": 300,
            "frequent_buyers": 50,
            "specific_emails": len(targeting.get("specific_emails", []))
        }
        
        return estimates.get(target_type, 100)
        
    except Exception:
        return 100  # Default estimate