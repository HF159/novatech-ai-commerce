"""
Admin WebSocket Chat Interface

Real-time WebSocket connection for admins to:
- Receive handoff notifications
- Join conversations
- Send messages to customers
- Get real-time updates
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, List, Optional
import json
import logging
from datetime import datetime

from app.models.conversation import ConversationState, ConversationStatus
from app.models.user import UserProfile
from app.api.deps import get_admin_user_from_token
from app.database.mongodb import save_conversation_message, get_conversation_history
from app.core.websocket_manager import websocket_manager

router = APIRouter()
logger = logging.getLogger(__name__)

# Global admin connection tracking
admin_connections: Dict[str, WebSocket] = {}
admin_conversations: Dict[str, str] = {}  # conversation_id -> admin_id

@router.websocket("/admin/chat")
async def admin_chat_websocket(websocket: WebSocket, token: str):
    """
    WebSocket endpoint for admin chat management
    """
    admin_user = None
    admin_id = None
    
    try:
        # Accept connection first
        await websocket.accept()
        
        # Authenticate admin
        try:
            admin_user = await get_admin_user_from_token(token)
            admin_id = admin_user.user_id
            
            # Store admin connection
            admin_connections[admin_id] = websocket
            
            # Send connection confirmation
            await websocket.send_text(json.dumps({
                "type": "connection_established",
                "admin_id": admin_id,
                "admin_name": admin_user.name,
                "timestamp": datetime.now().isoformat(),
                "message": "Admin chat connection established"
            }))
            
            logger.info(f"Admin {admin_user.name} connected to chat system")
            
        except Exception as e:
            await websocket.send_text(json.dumps({
                "type": "auth_error",
                "error": "Authentication failed",
                "message": str(e)
            }))
            await websocket.close()
            return
        
        # Main message handling loop
        while True:
            try:
                # Receive message from admin
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                message_type = message_data.get("type")
                
                if message_type == "join_conversation":
                    await handle_join_conversation(websocket, admin_user, message_data)
                
                elif message_type == "send_message":
                    await handle_send_message(websocket, admin_user, message_data)
                
                elif message_type == "typing_indicator":
                    await handle_typing_indicator(websocket, admin_user, message_data)
                
                elif message_type == "end_conversation":
                    await handle_end_conversation(websocket, admin_user, message_data)
                
                elif message_type == "get_conversations":
                    await handle_get_conversations(websocket, admin_user)
                
                elif message_type == "get_conversation_history":
                    await handle_get_conversation_history(websocket, admin_user, message_data)
                
                else:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "error": f"Unknown message type: {message_type}"
                    }))
                    
            except WebSocketDisconnect:
                break
                
            except Exception as e:
                logger.error(f"Error handling admin message: {str(e)}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "error": "Failed to process message",
                    "message": str(e)
                }))
    
    except WebSocketDisconnect:
        logger.info(f"Admin {admin_user.name if admin_user else 'unknown'} disconnected")
        
    except Exception as e:
        logger.error(f"Admin WebSocket error: {str(e)}")
        
    finally:
        # Cleanup on disconnect
        if admin_id and admin_id in admin_connections:
            del admin_connections[admin_id]
        
        # End any active conversations
        conversations_to_end = [conv_id for conv_id, admin in admin_conversations.items() if admin == admin_id]
        for conv_id in conversations_to_end:
            await end_admin_conversation_cleanup(conv_id, admin_id)

async def handle_join_conversation(websocket: WebSocket, admin_user: UserProfile, message_data: Dict):
    """Handle admin joining a conversation"""
    try:
        conversation_id = message_data.get("conversation_id")
        if not conversation_id:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "conversation_id is required"
            }))
            return
        
        # Check if conversation exists
        history = await get_conversation_history(conversation_id)
        if not history:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "Conversation not found"
            }))
            return
        
        # Mark admin as handling this conversation
        admin_conversations[conversation_id] = admin_user.user_id
        
        # Save admin join message
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=admin_user.user_id,
            role="system",
            content=f"{admin_user.name} has joined the conversation",
            message_type="system",
            metadata={
                "admin_joined": True,
                "admin_user_id": admin_user.user_id,
                "admin_name": admin_user.name
            }
        )
        
        # Notify customer that admin joined
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "admin_joined",
                "message": f"Hello! I'm {admin_user.name}, and I'm here to help you. How can I assist you today?",
                "admin_name": admin_user.name,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Send confirmation to admin
        await websocket.send_text(json.dumps({
            "type": "conversation_joined",
            "conversation_id": conversation_id,
            "message": "Successfully joined conversation",
            "timestamp": datetime.now().isoformat()
        }))
        
        logger.info(f"Admin {admin_user.name} joined conversation {conversation_id}")
        
    except Exception as e:
        logger.error(f"Failed to join conversation: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Failed to join conversation",
            "message": str(e)
        }))

async def handle_send_message(websocket: WebSocket, admin_user: UserProfile, message_data: Dict):
    """Handle admin sending a message"""
    try:
        conversation_id = message_data.get("conversation_id")
        content = message_data.get("content")
        
        if not conversation_id or not content:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "conversation_id and content are required"
            }))
            return
        
        # Check if admin is handling this conversation
        if admin_conversations.get(conversation_id) != admin_user.user_id:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "You are not handling this conversation"
            }))
            return
        
        # Save admin message
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=admin_user.user_id,
            role="assistant",  # Admin messages appear as assistant messages
            content=content,
            message_type="admin_message",
            metadata={
                "from_admin": True,
                "admin_user_id": admin_user.user_id,
                "admin_name": admin_user.name
            }
        )
        
        # Send message to customer
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "message",
                "content": content,
                "role": "assistant",
                "from_admin": True,
                "admin_name": admin_user.name,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Confirm to admin
        await websocket.send_text(json.dumps({
            "type": "message_sent",
            "conversation_id": conversation_id,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }))
        
    except Exception as e:
        logger.error(f"Failed to send message: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Failed to send message",
            "message": str(e)
        }))

async def handle_typing_indicator(websocket: WebSocket, admin_user: UserProfile, message_data: Dict):
    """Handle admin typing indicator"""
    try:
        conversation_id = message_data.get("conversation_id")
        
        if not conversation_id:
            return
        
        # Check if admin is handling this conversation
        if admin_conversations.get(conversation_id) != admin_user.user_id:
            return
        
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
        
    except Exception as e:
        logger.error(f"Failed to send typing indicator: {str(e)}")

async def handle_end_conversation(websocket: WebSocket, admin_user: UserProfile, message_data: Dict):
    """Handle admin ending a conversation"""
    try:
        conversation_id = message_data.get("conversation_id")
        
        if not conversation_id:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "conversation_id is required"
            }))
            return
        
        await end_admin_conversation_cleanup(conversation_id, admin_user.user_id)
        
        # Confirm to admin
        await websocket.send_text(json.dumps({
            "type": "conversation_ended",
            "conversation_id": conversation_id,
            "message": "Conversation ended successfully",
            "timestamp": datetime.now().isoformat()
        }))
        
    except Exception as e:
        logger.error(f"Failed to end conversation: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Failed to end conversation",
            "message": str(e)
        }))

async def handle_get_conversations(websocket: WebSocket, admin_user: UserProfile):
    """Get list of conversations needing admin attention"""
    try:
        # Import here to avoid circular imports
        from app.database.mongodb import get_active_conversations
        
        conversations = await get_active_conversations()
        
        # Filter for conversations needing admin attention
        filtered_conversations = []
        for conv in conversations:
            if (conv.get("handoff_requested") or 
                conv.get("is_admin_active") or 
                conv.get("current_status") in ["handoff_requested", "waiting_for_admin", "admin_active"]):
                
                filtered_conversations.append({
                    "conversation_id": conv.get("conversation_id"),
                    "user_id": conv.get("user_id"),
                    "user_name": conv.get("user_name", "Unknown User"),
                    "current_status": conv.get("current_status"),
                    "handoff_reason": conv.get("handoff_reason"),
                    "handoff_requested_at": conv.get("handoff_requested_at"),
                    "last_message": conv.get("last_message"),
                    "last_message_at": conv.get("last_message_at"),
                    "priority": conv.get("priority", "normal")
                })
        
        await websocket.send_text(json.dumps({
            "type": "conversations_list",
            "conversations": filtered_conversations,
            "total": len(filtered_conversations)
        }))
        
    except Exception as e:
        logger.error(f"Failed to get conversations: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Failed to get conversations",
            "message": str(e)
        }))

async def handle_get_conversation_history(websocket: WebSocket, admin_user: UserProfile, message_data: Dict):
    """Get conversation history for admin"""
    try:
        conversation_id = message_data.get("conversation_id")
        
        if not conversation_id:
            await websocket.send_text(json.dumps({
                "type": "error",
                "error": "conversation_id is required"
            }))
            return
        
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
        
        await websocket.send_text(json.dumps({
            "type": "conversation_history",
            "conversation_id": conversation_id,
            "history": formatted_history,
            "total_messages": len(formatted_history)
        }))
        
    except Exception as e:
        logger.error(f"Failed to get conversation history: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "error": "Failed to get conversation history",
            "message": str(e)
        }))

async def end_admin_conversation_cleanup(conversation_id: str, admin_id: str):
    """Clean up when admin ends conversation"""
    try:
        # Remove from active conversations
        if conversation_id in admin_conversations:
            del admin_conversations[conversation_id]
        
        # Save end message
        await save_conversation_message(
            conversation_id=conversation_id,
            user_id=admin_id,
            role="system",
            content="Admin has ended the conversation. AI assistant is now available.",
            message_type="system",
            metadata={
                "admin_ended": True,
                "admin_user_id": admin_id
            }
        )
        
        # Notify customer
        await websocket_manager.send_message_to_user(
            conversation_id=conversation_id,
            message={
                "type": "admin_ended",
                "message": "Thank you for contacting us. Your AI assistant is now available to help.",
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to cleanup conversation: {str(e)}")

# Utility function to broadcast to all admins
async def broadcast_to_admins(message: Dict):
    """Broadcast message to all connected admins"""
    disconnected_admins = []
    
    for admin_id, websocket in admin_connections.items():
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.warning(f"Failed to send to admin {admin_id}: {str(e)}")
            disconnected_admins.append(admin_id)
    
    # Clean up disconnected admins
    for admin_id in disconnected_admins:
        if admin_id in admin_connections:
            del admin_connections[admin_id]