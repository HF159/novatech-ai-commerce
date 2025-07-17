"""
Admin Chat Management API Endpoints

Allows admins to:
- View active conversations
- Join/takeover conversations from AI
- Send messages to customers
- Manage conversation status
"""

from fastapi import APIRouter, HTTPException, Depends, WebSocket, WebSocketDisconnect
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import logging

from app.models.conversation import (
    ConversationState, HandoffRequest, AdminJoinRequest, AdminMessage,
    ConversationStatus, HandoffReason
)
from app.models.user import UserProfile
from app.api.deps import get_current_user, get_admin_user
from app.core.websocket_manager import websocket_manager
from app.database.mongodb import (
    get_conversation_history, save_conversation_message, 
    get_active_conversations, update_conversation_status
)
from app.services.ai_service import ai_service

router = APIRouter()
logger = logging.getLogger(__name__)

# Global conversation state tracking
active_conversations: Dict[str, ConversationState] = {}
admin_connections: Dict[str, WebSocket] = {}

@router.get("/conversations/active")
async def get_active_conversations_list(
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Get list of active conversations that need or have admin attention
    """
    try:
        # Get conversations from database
        conversations = await get_active_conversations()
        
        # Filter for conversations that need admin attention
        admin_conversations = []
        for conv in conversations:
            # Include conversations that have handoff requested or admin is active
            if (conv.get("handoff_requested") or 
                conv.get("is_admin_active") or 
                conv.get("current_status") in ["handoff_requested", "waiting_for_admin", "admin_active"]):
                
                admin_conversations.append({
                    "conversation_id": conv.get("conversation_id"),
                    "user_id": conv.get("user_id"),
                    "user_name": conv.get("user_name", "Unknown User"),
                    "current_status": conv.get("current_status"),
                    "handoff_reason": conv.get("handoff_reason"),
                    "handoff_requested_at": conv.get("handoff_requested_at"),
                    "admin_user_id": conv.get("admin_user_id"),
                    "admin_name": conv.get("admin_name"),
                    "last_message": conv.get("last_message"),
                    "last_message_at": conv.get("last_message_at"),
                    "priority": conv.get("priority", "normal")
                })
        
        return {
            "conversations": admin_conversations,
            "total": len(admin_conversations),
            "waiting_for_admin": len([c for c in admin_conversations if c["current_status"] == "waiting_for_admin"]),
            "admin_active": len([c for c in admin_conversations if c["current_status"] == "admin_active"])
        }
        
    except Exception as e:
        logger.error(f"Failed to get active conversations: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch conversations")

@router.post("/conversations/{conversation_id}/handoff")
async def request_handoff(
    conversation_id: str,
    handoff_data: HandoffRequest,
    current_user: UserProfile = Depends(get_current_user)
):
    """
    Request human handoff for a conversation (can be called by user or AI)
    """
    try:
        # Update conversation state
        if conversation_id in active_conversations:
            conversation_state = active_conversations[conversation_id]
            conversation_state.request_handoff(handoff_data.reason)
        else:
            # Create new conversation state
            conversation_state = ConversationState(
                conversation_id=conversation_id,
                user_id=handoff_data.user_id
            )
            conversation_state.request_handoff(handoff_data.reason)
            active_conversations[conversation_id] = conversation_state
        
        # Save handoff request to database
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=handoff_data.user_id,
            role="system",
            content=f"Human handoff requested: {handoff_data.reason.value}",
            message_type="system",
            metadata={
                "handoff_reason": handoff_data.reason.value,
                "handoff_message": handoff_data.message,
                "priority": handoff_data.priority
            }
        )
        
        # Update conversation status in database
        await update_conversation_status(
            conversation_id=conversation_id,
            status=ConversationStatus.HANDOFF_REQUESTED.value,
            handoff_requested=True,
            handoff_reason=handoff_data.reason.value,
            handoff_requested_at=datetime.now()
        )
        
        # Notify all connected admins about the handoff request
        await notify_admins_about_handoff(conversation_id, handoff_data)
        
        return {
            "success": True,
            "message": "Handoff request created",
            "conversation_id": conversation_id,
            "status": "handoff_requested"
        }
        
    except Exception as e:
        logger.error(f"Failed to request handoff: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to request handoff")

@router.post("/conversations/{conversation_id}/join")
async def admin_join_conversation(
    conversation_id: str,
    join_data: AdminJoinRequest,
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Admin joins a conversation to take over from AI
    """
    try:
        # Update conversation state
        if conversation_id in active_conversations:
            conversation_state = active_conversations[conversation_id]
        else:
            # Get conversation from database
            conversation = await get_conversation_history(conversation_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            conversation_state = ConversationState(
                conversation_id=conversation_id,
                user_id=conversation[0].get("user_id") if conversation else "unknown"
            )
            active_conversations[conversation_id] = conversation_state
        
        # Admin joins the conversation
        conversation_state.admin_join(join_data.admin_user_id, join_data.admin_name)
        
        # Save admin join message to database
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=join_data.admin_user_id,
            role="system",
            content=f"{join_data.admin_name} has joined the conversation",
            message_type="system",
            metadata={
                "admin_joined": True,
                "admin_user_id": join_data.admin_user_id,
                "admin_name": join_data.admin_name
            }
        )
        
        # Update conversation status in database
        await update_conversation_status(
            conversation_id=conversation_id,
            status=ConversationStatus.ADMIN_JOINED.value,
            admin_user_id=join_data.admin_user_id,
            admin_name=join_data.admin_name,
            admin_joined_at=datetime.now(),
            is_admin_active=True
        )
        
        # Notify customer that admin has joined
        await notify_customer_admin_joined(conversation_id, join_data.admin_name)
        
        return {
            "success": True,
            "message": "Admin joined conversation",
            "conversation_id": conversation_id,
            "admin_name": join_data.admin_name,
            "status": "admin_joined"
        }
        
    except Exception as e:
        logger.error(f"Failed to join conversation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to join conversation")

@router.post("/conversations/{conversation_id}/message")
async def send_admin_message(
    conversation_id: str,
    message_data: AdminMessage,
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Send message as admin to customer
    """
    try:
        # Update conversation state
        if conversation_id in active_conversations:
            conversation_state = active_conversations[conversation_id]
            conversation_state.admin_active()
        
        # Save admin message to database
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=message_data.admin_user_id,
            role="assistant",  # Admin messages appear as assistant messages
            content=message_data.content,
            message_type="admin_message",
            metadata={
                "from_admin": True,
                "admin_user_id": message_data.admin_user_id,
                "message_type": message_data.message_type
            }
        )
        
        # Send message to customer via WebSocket
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "admin_message",
                "content": message_data.content,
                "admin_user_id": message_data.admin_user_id,
                "timestamp": datetime.now().isoformat(),
                "from_admin": True
            }
        )
        
        return {
            "success": True,
            "message": "Message sent to customer",
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to send admin message: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to send message")

@router.post("/conversations/{conversation_id}/typing")
async def admin_typing_indicator(
    conversation_id: str,
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Send typing indicator to customer
    """
    try:
        # Update conversation state
        if conversation_id in active_conversations:
            conversation_state = active_conversations[conversation_id]
            conversation_state.admin_typing()
        
        # Send typing indicator to customer
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "typing_indicator",
                "admin_typing": True,
                "admin_name": admin_user.name,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        return {"success": True, "message": "Typing indicator sent"}
        
    except Exception as e:
        logger.error(f"Failed to send typing indicator: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to send typing indicator")

@router.post("/conversations/{conversation_id}/end")
async def end_admin_conversation(
    conversation_id: str,
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Admin ends the conversation and returns control to AI
    """
    try:
        # Update conversation state
        if conversation_id in active_conversations:
            conversation_state = active_conversations[conversation_id]
            conversation_state.admin_disconnect()
        
        # Save end conversation message
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=admin_user.user_id,
            role="system",
            content=f"{admin_user.name} has ended the conversation. AI assistant is now available.",
            message_type="system",
            metadata={
                "admin_ended": True,
                "admin_user_id": admin_user.user_id,
                "admin_name": admin_user.name
            }
        )
        
        # Update conversation status in database
        await update_conversation_status(
            conversation_id=conversation_id,
            status=ConversationStatus.IDLE.value,
            is_admin_active=False
        )
        
        # Notify customer that AI is back
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "admin_ended",
                "message": "Thank you for contacting us. Your AI assistant is now available to help.",
                "timestamp": datetime.now().isoformat()
            }
        )
        
        return {
            "success": True,
            "message": "Conversation ended, AI assistant restored",
            "conversation_id": conversation_id
        }
        
    except Exception as e:
        logger.error(f"Failed to end conversation: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to end conversation")

@router.get("/conversations/{conversation_id}/history")
async def get_conversation_history_for_admin(
    conversation_id: str,
    admin_user: UserProfile = Depends(get_admin_user)
):
    """
    Get conversation history for admin review
    """
    try:
        history = await get_conversation_history(conversation_id)
        
        # Format history for admin view
        formatted_history = []
        for message in history:
            formatted_history.append({
                "id": message.get("id"),
                "role": message.get("role"),
                "content": message.get("content"),
                "timestamp": message.get("timestamp"),
                "from_admin": message.get("metadata", {}).get("from_admin", False),
                "admin_name": message.get("metadata", {}).get("admin_name"),
                "message_type": message.get("message_type")
            })
        
        return {
            "conversation_id": conversation_id,
            "history": formatted_history,
            "total_messages": len(formatted_history)
        }
        
    except Exception as e:
        logger.error(f"Failed to get conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch conversation history")

# Helper functions

async def notify_admins_about_handoff(conversation_id: str, handoff_data: HandoffRequest):
    """Notify all connected admins about handoff request"""
    try:
        notification = {
            "type": "handoff_request",
            "conversation_id": conversation_id,
            "user_id": handoff_data.user_id,
            "reason": handoff_data.reason.value,
            "message": handoff_data.message,
            "priority": handoff_data.priority,
            "timestamp": datetime.now().isoformat()
        }
        
        # Send to all connected admins
        for admin_id, websocket in admin_connections.items():
            try:
                await websocket.send_text(json.dumps(notification))
            except Exception as e:
                logger.warning(f"Failed to notify admin {admin_id}: {str(e)}")
                
    except Exception as e:
        logger.error(f"Failed to notify admins: {str(e)}")

async def notify_customer_admin_joined(conversation_id: str, admin_name: str):
    """Notify customer that admin has joined"""
    try:
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "admin_joined",
                "message": f"Hello! I'm {admin_name}, and I'm here to help you. How can I assist you today?",
                "admin_name": admin_name,
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        logger.error(f"Failed to notify customer: {str(e)}")