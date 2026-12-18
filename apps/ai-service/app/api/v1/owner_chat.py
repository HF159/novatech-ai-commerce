"""
Owner Chat API

Special chat endpoints for store owners with AI actions capabilities
including coupon creation, email campaigns, and report generation.
"""

from fastapi import APIRouter, HTTPException, Depends, WebSocket, WebSocketDisconnect
from typing import Optional, Dict, Any, List
import json
import logging
from datetime import datetime

from app.models.user import UserRole
from app.models.conversation import ChatMessage, MessageRole, MessageType
from app.api.deps import require_user, get_mongodb
from app.services.ai_actions_service import ai_actions_service
from app.services.mobile_notifications_service import mobile_notifications_service
from app.core.websocket_manager import websocket_manager

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.auth import TokenData


router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/message")
async def send_owner_message(
    message_data: Dict[str, Any],
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Send message to AI assistant with owner actions capabilities
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        message_content = message_data.get("message", "")
        conversation_id = message_data.get("conversation_id")
        
        if not message_content.strip():
            raise HTTPException(status_code=400, detail="Message content is required")
        
        # Get conversation history for context
        conversation_history = []
        if conversation_id:
            # Get recent conversation history
            conversations = await db.conversations.find({
                "conversation_id": conversation_id,
                "user_id": user.user_id
            }).sort("updated_at", -1).limit(1).to_list(length=1)
            
            if conversations:
                conversation_history = conversations[0].get("messages", [])[-10:]  # Last 10 messages
        
        # Process message with AI Actions service
        response = await ai_actions_service.process_owner_message(
            message=message_content,
            owner_id=user.user_id,
            conversation_id=conversation_id or f"owner_chat_{user.user_id}_{int(datetime.now().timestamp())}",
            conversation_history=conversation_history
        )
        
        # Save the conversation
        user_message = ChatMessage(
            role=MessageRole.USER,
            content=message_content,
            message_type=MessageType.CHAT,
            timestamp=datetime.now()
        )
        
        ai_message = ChatMessage(
            role=MessageRole.ASSISTANT,
            content=response["content"],
            message_type=MessageType.CHAT,
            timestamp=datetime.now(),
            metadata={
                "actions_created": response.get("actions_created", []),
                "owner_mood_detected": response.get("owner_mood_detected"),
                "function_call_made": response.get("function_call_made", False)
            }
        )
        
        # Save both messages
        from app.database.mongodb import save_conversation_message
        await save_conversation_message(user.user_id, user_message, conversation_id)
        await save_conversation_message(user.user_id, ai_message, conversation_id)
        
        # Format response
        formatted_response = {
            "response": response["content"],
            "actions_created": response.get("actions_created", []),
            "owner_mood_detected": response.get("owner_mood_detected"),
            "function_call_made": response.get("function_call_made", False),
            "conversation_id": conversation_id,
            "timestamp": response["timestamp"]
        }
        
        # If actions were created, include action details
        if response.get("actions_created"):
            action_summaries = []
            for action in response["actions_created"]:
                action_summaries.append({
                    "action_id": action.action_id,
                    "action_type": action.action_type.value,
                    "status": action.status.value,
                    "expires_at": action.expires_at.isoformat(),
                    "priority": action.priority.value
                })
            formatted_response["pending_actions"] = action_summaries
        
        return formatted_response
        
    except Exception as e:
        logger.error(f"Failed to process owner message: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process message")


@router.get("/conversation/{conversation_id}")
async def get_owner_conversation(
    conversation_id: str,
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get owner conversation history with action context
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get conversation
        conversation = await db.conversations.find_one({
            "conversation_id": conversation_id,
            "user_id": user.user_id
        })
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Get related actions
        actions = await db.ai_actions.find({
            "owner_id": user.user_id,
            "conversation_id": conversation_id
        }).sort("created_at", -1).to_list(length=None)
        
        # Format messages with action context
        messages = conversation.get("messages", [])
        formatted_messages = []
        
        for msg in messages:
            formatted_msg = {
                "role": msg.get("role"),
                "content": msg.get("content"),
                "timestamp": msg.get("timestamp"),
                "message_type": msg.get("message_type", "text"),
                "metadata": msg.get("metadata", {})
            }
            
            # Add action context if this message created actions
            if msg.get("metadata", {}).get("actions_created"):
                related_actions = [
                    action for action in actions
                    if action.get("created_at") and msg.get("timestamp") and
                    abs((action["created_at"] - msg["timestamp"]).total_seconds()) < 60
                ]
                formatted_msg["related_actions"] = [
                    {
                        "action_id": action["action_id"],
                        "action_type": action["action_type"],
                        "status": action["status"]
                    }
                    for action in related_actions
                ]
            
            formatted_messages.append(formatted_msg)
        
        return {
            "conversation_id": conversation_id,
            "messages": formatted_messages,
            "total_messages": len(formatted_messages),
            "related_actions": [
                {
                    "action_id": action["action_id"],
                    "action_type": action["action_type"],
                    "status": action["status"],
                    "created_at": action["created_at"]
                }
                for action in actions
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to get owner conversation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve conversation")


@router.get("/suggestions")
async def get_ai_suggestions(
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get AI suggestions for the owner based on business data
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # This would analyze business data and generate suggestions
        # For now, return mock suggestions
        suggestions = [
            {
                "type": "coupon_suggestion",
                "title": "Weekend Sales Boost",
                "description": "Sales are 15% below last week. Consider creating a weekend discount coupon.",
                "suggested_action": "create_coupon",
                "parameters": {
                    "discount_value": 15,
                    "expires_hours": 48,
                    "description": "Weekend Special"
                },
                "confidence": 0.85
            },
            {
                "type": "email_suggestion", 
                "title": "Cart Abandoners Follow-up",
                "description": "25 customers abandoned carts in the last 24 hours. Send a reminder email.",
                "suggested_action": "send_email",
                "parameters": {
                    "target_type": "cart_abandoners",
                    "subject": "Complete Your Purchase - Don't Miss Out!",
                    "include_coupon": True
                },
                "confidence": 0.92
            },
            {
                "type": "report_suggestion",
                "title": "Weekly Performance Review",
                "description": "Generate your weekly business performance report.",
                "suggested_action": "generate_report",
                "parameters": {
                    "report_type": "sales_summary",
                    "date_range_days": 7
                },
                "confidence": 0.95
            }
        ]
        
        return {
            "suggestions": suggestions,
            "generated_at": datetime.now().isoformat(),
            "owner_id": user.user_id
        }
        
    except Exception as e:
        logger.error(f"Failed to get AI suggestions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve suggestions")


@router.post("/quick-action")
async def execute_quick_action(
    action_data: Dict[str, Any],
    user: "TokenData" = Depends(require_user)
):
    """
    Execute quick actions (like accepting AI suggestions)
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        action_type = action_data.get("action_type")
        parameters = action_data.get("parameters", {})
        
        # Create a quick message for AI processing
        if action_type == "create_coupon":
            message = f"Create a {parameters.get('discount_value', 10)}% discount coupon"
        elif action_type == "send_email":
            message = f"Send email campaign to {parameters.get('target_type', 'all_customers')}"
        elif action_type == "generate_report":
            message = f"Generate {parameters.get('report_type', 'sales_summary')} report"
        else:
            raise HTTPException(status_code=400, detail="Invalid action type")
        
        # Add parameters to message
        if parameters:
            message += f" with parameters: {json.dumps(parameters)}"
        
        # Process with AI Actions service
        response = await ai_actions_service.process_owner_message(
            message=message,
            owner_id=user.user_id,
            conversation_id=f"quick_action_{user.user_id}_{int(datetime.now().timestamp())}",
            conversation_history=[]
        )
        
        return {
            "success": True,
            "message": "Quick action processed",
            "actions_created": response.get("actions_created", []),
            "ai_response": response["content"]
        }
        
    except Exception as e:
        logger.error(f"Failed to execute quick action: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to execute quick action")


@router.websocket("/ws")
async def owner_chat_websocket(
    websocket: WebSocket,
    token: str,
    db=Depends(get_mongodb)
):
    """
    WebSocket endpoint for real-time owner chat with actions
    """
    try:
        # Authenticate user
        from app.api.deps import get_admin_user_from_token
        user = await get_admin_user_from_token(token)
        
        await websocket.accept()
        connection_id = f"owner_chat_{user.user_id}_{int(datetime.now().timestamp())}"
        
        # Add to WebSocket manager
        websocket_manager.add_connection(connection_id, websocket, user.user_id)
        
        try:
            while True:
                # Receive message
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                if message_data.get("type") == "chat_message":
                    # Process with AI Actions service
                    response = await ai_actions_service.process_owner_message(
                        message=message_data["content"],
                        owner_id=user.user_id,
                        conversation_id=message_data.get("conversation_id"),
                        conversation_history=[]
                    )
                    
                    # Send response
                    await websocket.send_text(json.dumps({
                        "type": "ai_response",
                        "content": response["content"],
                        "actions_created": response.get("actions_created", []),
                        "owner_mood_detected": response.get("owner_mood_detected"),
                        "timestamp": response["timestamp"]
                    }))
                
                elif message_data.get("type") == "get_notifications":
                    # Get pending notifications
                    notifications = await mobile_notifications_service.get_user_notifications(
                        user.user_id, limit=20, unread_only=True
                    )
                    
                    await websocket.send_text(json.dumps({
                        "type": "notifications",
                        "notifications": notifications
                    }))
                
                elif message_data.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                
        except WebSocketDisconnect:
            pass
        except Exception as e:
            logger.error(f"WebSocket error: {str(e)}")
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "An error occurred"
            }))
    
    except Exception as e:
        logger.error(f"Failed to establish owner chat WebSocket: {str(e)}")
        await websocket.close(code=1000, reason="Authentication failed")
    
    finally:
        # Clean up connection
        if 'connection_id' in locals():
            websocket_manager.remove_connection(connection_id)


@router.get("/dashboard")
async def get_owner_dashboard(
    user: "TokenData" = Depends(require_user),
    db=Depends(get_mongodb)
):
    """
    Get owner dashboard with AI actions summary
    """
    try:
        # Verify owner/admin role
        if user.role not in [UserRole.OWNER, UserRole.ADMIN]:
            raise HTTPException(status_code=403, detail="Owner access required")
        
        # Get pending actions summary
        from app.services.action_timeout_service import action_timeout_service
        pending_summary = await action_timeout_service.get_pending_actions_summary(user.user_id)
        
        # Get recent actions
        recent_actions = await db.ai_actions.find({
            "owner_id": user.user_id
        }).sort("created_at", -1).limit(10).to_list(length=10)
        
        # Get unread notifications count
        unread_count = await mobile_notifications_service.get_unread_count(user.user_id)
        
        # Get recent reports
        recent_reports = await db.saved_reports.find({
            "owner_id": user.user_id,
            "archived": False
        }).sort("created_at", -1).limit(5).to_list(length=5)
        
        return {
            "owner_id": user.user_id,
            "pending_actions": pending_summary,
            "recent_actions": [
                {
                    "action_id": action["action_id"],
                    "action_type": action["action_type"],
                    "status": action["status"],
                    "created_at": action["created_at"]
                }
                for action in recent_actions
            ],
            "unread_notifications": unread_count,
            "recent_reports": [
                {
                    "report_id": report["report_id"],
                    "title": report["title"],
                    "report_type": report["report_type"],
                    "created_at": report["created_at"]
                }
                for report in recent_reports
            ],
            "dashboard_generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get owner dashboard: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard")