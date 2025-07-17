"""
WebSocket Chat Endpoints

Real-time chat endpoints for AI assistant integration.
"""

import json
import logging
from typing import Dict, Any
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from uuid import uuid4

from app.core.websocket_manager import (
    websocket_manager, create_chat_message, create_error_message,
    create_system_message, MessageType
)
from app.core.auth import WebSocketAuth, AuthenticationError
from app.core.rate_limiter import websocket_rate_limiter
from app.core.error_responses import ErrorResponse, create_rate_limit_error, create_auth_error, create_ai_error
from app.services.ai_service import ai_service
from app.models.conversation import MessageCreate

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/chat/demo")
async def websocket_chat_demo_endpoint(
    websocket: WebSocket,
    user_id: str = Query(default="demo_user", description="User identifier")
):
    """
    Demo WebSocket endpoint for real AI customer service (no authentication required for testing)
    This shows the Customer AI with real Laravel data integration
    """
    await websocket.accept()
    connection_id = f"demo_{user_id}"
    
    try:
        # Send welcome message
        await websocket.send_text(json.dumps({
            "type": "system",
            "content": "Welcome! I'm your AI shopping assistant. I can help you find products, check your orders, and provide recommendations using real store data. How can I help you today?",
            "connection_id": connection_id
        }))
        
        # Message loop
        while True:
            try:
                # Receive message
                data = await websocket.receive_text()
                message_data = json.loads(data)
                
                content = message_data.get("content", "")
                
                if not content.strip():
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "content": "Please provide a message."
                    }))
                    continue
                
                # Send typing indicator
                await websocket.send_text(json.dumps({
                    "type": "typing",
                    "is_typing": True,
                    "message": "AI is processing your request..."
                }))
                
                # Process with real Customer AI service
                try:
                    session_context = await websocket_manager.get_user_session(user_id)
                    
                    # CRITICAL FIX: Save user message to MongoDB before AI processing
                    from app.database.mongodb import save_conversation_message
                    from app.models.conversation import ChatMessage, MessageRole, MessageType
                    
                    user_message = ChatMessage(
                        role=MessageRole.USER,
                        content=content,
                        message_type=MessageType.CHAT,
                        timestamp=datetime.now()
                    )
                    
                    # Save user message to conversation
                    await save_conversation_message(
                        user_id=user_id,
                        message=user_message,
                        conversation_id=connection_id
                    )
                    
                    # Use real AI with full Laravel integration
                    ai_response = await ai_service.process_user_message(
                        user_id=user_id,
                        message=content,
                        session_context=session_context,
                        conversation_id=connection_id
                    )
                    
                    # Stop typing indicator
                    await websocket.send_text(json.dumps({
                        "type": "typing",
                        "is_typing": False
                    }))
                    
                    response = {
                        "type": "chat",
                        "content": ai_response.content,
                        "recommendations": ai_response.recommendations or [],
                        "user_id": user_id,
                        "timestamp": ai_response.timestamp.isoformat() if ai_response.timestamp else datetime.now().isoformat(),
                        "processing_time": ai_response.processing_time,
                        "user_intent": ai_response.user_intent,
                        "entities_found": ai_response.entities_found,
                        "function_calls": [call.dict() for call in ai_response.function_calls] if ai_response.function_calls else []
                    }
                    
                except Exception as e:
                    logger.error(f"Customer AI error: {str(e)}")
                    
                    # Stop typing indicator
                    await websocket.send_text(json.dumps({
                        "type": "typing",
                        "is_typing": False
                    }))
                    
                    response = {
                        "type": "error",
                        "content": "I apologize, but I'm having technical difficulties right now. Please try again in a moment.",
                        "error_code": "AI_SERVICE_ERROR",
                        "user_id": user_id,
                        "timestamp": datetime.now().isoformat()
                    }
                
                await websocket.send_text(json.dumps(response))
                
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "content": "Invalid message format. Please send valid JSON.",
                    "error_code": "JSON_ERROR"
                }))
                
    except WebSocketDisconnect:
        logger.info(f"Demo WebSocket disconnected: {connection_id}")
    except Exception as e:
        logger.error(f"Demo WebSocket error: {e}")

@router.websocket("/chat")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    token: str = Query(..., description="JWT or Sanctum authentication token"),
    user_id: str = Query(..., description="User identifier")
):
    """
    WebSocket endpoint for real-time AI chat - Now supports both JWT and Sanctum tokens!
    
    Query Parameters:
        token: JWT or Sanctum authentication token
        user_id: User identifier for the chat session
    """
    connection_id = str(uuid4())
    
    try:
        # Accept WebSocket connection
        connection = await websocket_manager.connect(websocket, connection_id)
        
        # Authenticate user (now handles both JWT and Sanctum tokens)
        if not await websocket_manager.authenticate(connection_id, token):
            await connection.send_message(create_error_message(
                "Authentication failed - invalid token",
                "AUTH_ERROR"
            ))
            await websocket_manager.disconnect(connection_id)
            return
        
        # Send welcome message
        await connection.send_message(create_system_message(
            "Connected to AI assistant. How can I help you today?",
            "success"
        ))
        
        # Main message loop
        while True:
            try:
                # Receive message from client
                message_data = await connection.receive_message()
                
                # Validate message format
                if not isinstance(message_data, dict) or "content" not in message_data:
                    await connection.send_message(create_error_message(
                        "Invalid message format",
                        "INVALID_FORMAT"
                    ))
                    continue
                
                message_type = message_data.get("type", "chat")
                
                if message_type == "chat":
                    await handle_chat_message(connection, message_data, user_id)
                
                elif message_type == "typing":
                    await handle_typing_indicator(connection, message_data, user_id)
                
                elif message_type == "heartbeat":
                    await handle_heartbeat(connection)
                
                else:
                    await connection.send_message(create_error_message(
                        f"Unknown message type: {message_type}",
                        "UNKNOWN_TYPE"
                    ))
                
            except json.JSONDecodeError:
                await connection.send_message(create_error_message(
                    "Invalid JSON format",
                    "JSON_ERROR"
                ))
                continue
                
            except Exception as e:
                logger.error(f"Error processing message for {connection_id}: {str(e)}")
                await connection.send_message(create_error_message(
                    "Error processing message",
                    "PROCESSING_ERROR"
                ))
                continue
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {connection_id}")
    
    except Exception as e:
        logger.error(f"WebSocket error for {connection_id}: {str(e)}")
    
    finally:
        # Clean up connection
        await websocket_manager.disconnect(connection_id)

async def handle_chat_message(connection, message_data: Dict[str, Any], user_id: str):
    """
    Handle chat message from user
    
    Args:
        connection: WebSocket connection
        message_data: Message data from client
        user_id: User identifier
    """
    try:
        content = message_data["content"].strip()
        
        if not content:
            await connection.send_message(ErrorResponse.empty_message())
            return
        
        # Check message length
        if len(content) > 1000:
            await connection.send_message(ErrorResponse.message_too_long(1000))
            return
        
        # Check rate limits
        is_allowed, rate_limit_reason = websocket_rate_limiter.is_allowed(
            user_id, 
            connection.connection_id
        )
        
        if not is_allowed:
            await connection.send_message(create_rate_limit_error(60))
            return
        
        # Get session context
        session_context = await websocket_manager.get_user_session(user_id)
        
        # CRITICAL FIX: Save user message to MongoDB before AI processing
        from app.database.mongodb import save_conversation_message
        from app.models.conversation import ChatMessage, MessageRole, MessageType
        
        user_message = ChatMessage(
            role=MessageRole.USER,
            content=content,
            message_type=MessageType.CHAT,
            timestamp=datetime.now()
        )
        
        # Save user message to conversation
        await save_conversation_message(
            user_id=user_id,
            message=user_message,
            conversation_id=connection.connection_id
        )
        
        # Send typing indicator to show AI is processing
        await connection.send_message({
            "type": "typing",
            "is_typing": True,
            "message": "AI is thinking..."
        })
        
        # Process message with AI service (use connection_id as conversation_id for memory consistency)
        ai_response = await ai_service.process_user_message(
            user_id=user_id,
            message=content,
            session_context=session_context,
            conversation_id=connection.connection_id
        )
        
        # Stop typing indicator
        await connection.send_message({
            "type": "typing",
            "is_typing": False
        })
        
        # Send AI response
        response_message = create_chat_message(
            content=ai_response.content,
            recommendations=ai_response.recommendations,
            message_id=ai_response.message_id,
            processing_time=ai_response.processing_time,
            tokens_used=ai_response.tokens_used,
            user_intent=ai_response.user_intent,
            entities_found=ai_response.entities_found
        )
        
        await connection.send_message(response_message)
        
        # Update session context if available
        if session_context:
            await websocket_manager.update_user_session(user_id, session_context)
        
    except Exception as e:
        logger.error(f"Error handling chat message: {str(e)}")
        await connection.send_message(create_ai_error())

async def handle_typing_indicator(connection, message_data: Dict[str, Any], user_id: str):
    """
    Handle typing indicator from user
    
    Args:
        connection: WebSocket connection
        message_data: Message data from client
        user_id: User identifier
    """
    try:
        is_typing = message_data.get("is_typing", False)
        
        # Broadcast typing status to other connections (if needed)
        # For now, just acknowledge
        await connection.send_message({
            "type": "typing_ack",
            "user_id": user_id,
            "is_typing": is_typing
        })
        
    except Exception as e:
        logger.error(f"Error handling typing indicator: {str(e)}")

async def handle_heartbeat(connection):
    """
    Handle heartbeat/ping message
    
    Args:
        connection: WebSocket connection
    """
    try:
        await connection.send_message({
            "type": "heartbeat",
            "timestamp": connection.last_activity.isoformat(),
            "status": "alive"
        })
        
    except Exception as e:
        logger.error(f"Error handling heartbeat: {str(e)}")

@router.websocket("/chat/admin")
async def websocket_admin_endpoint(
    websocket: WebSocket,
    token: str = Query(..., description="Admin JWT token")
):
    """
    WebSocket endpoint for admin monitoring
    
    Query Parameters:
        token: Admin JWT authentication token
    """
    connection_id = f"admin_{uuid4()}"
    
    try:
        # Accept connection
        connection = await websocket_manager.connect(websocket, connection_id)
        
        # Authenticate admin user
        try:
            token_data = await WebSocketAuth.authenticate(token)
            if token_data.role not in ["admin", "owner"]:
                await connection.send_message(create_error_message(
                    "Admin access required",
                    "ACCESS_DENIED"
                ))
                await websocket_manager.disconnect(connection_id)
                return
        except AuthenticationError:
            await connection.send_message(create_error_message(
                "Authentication failed",
                "AUTH_ERROR"
            ))
            await websocket_manager.disconnect(connection_id)
            return
        
        # Send initial stats
        stats = websocket_manager.get_connection_stats()
        await connection.send_message({
            "type": "admin_stats",
            "data": stats
        })
        
        # Admin monitoring loop
        while True:
            try:
                message_data = await connection.receive_message()
                command = message_data.get("command")
                
                if command == "get_stats":
                    stats = websocket_manager.get_connection_stats()
                    await connection.send_message({
                        "type": "stats_response",
                        "data": stats
                    })
                
                elif command == "get_user_connections":
                    user_id = message_data.get("user_id")
                    if user_id:
                        connections = websocket_manager.get_user_connections(user_id)
                        await connection.send_message({
                            "type": "user_connections_response",
                            "user_id": user_id,
                            "connections": connections
                        })
                
                elif command == "broadcast_message":
                    message = message_data.get("message", "System announcement")
                    await websocket_manager.broadcast({
                        "type": "system_announcement",
                        "message": message,
                        "from": "admin"
                    })
                    
                    await connection.send_message({
                        "type": "broadcast_sent",
                        "message": "Message broadcasted successfully"
                    })
                
                else:
                    await connection.send_message(create_error_message(
                        f"Unknown admin command: {command}",
                        "UNKNOWN_COMMAND"
                    ))
                
            except json.JSONDecodeError:
                await connection.send_message(create_error_message(
                    "Invalid JSON format",
                    "JSON_ERROR"
                ))
                
            except Exception as e:
                logger.error(f"Admin endpoint error: {str(e)}")
                await connection.send_message(create_error_message(
                    "Error processing admin command",
                    "ADMIN_ERROR"
                ))
    
    except WebSocketDisconnect:
        logger.info(f"Admin WebSocket disconnected: {connection_id}")
    
    except Exception as e:
        logger.error(f"Admin WebSocket error: {str(e)}")
    
    finally:
        await websocket_manager.disconnect(connection_id)

# WebSocket utility endpoints

@router.get("/stats")
async def get_websocket_stats():
    """
    Get WebSocket connection statistics
    
    Returns:
        Dict: Connection statistics
    """
    return websocket_manager.get_connection_stats()

@router.post("/broadcast")
async def broadcast_message(
    message: str,
    message_type: str = "system",
    exclude_user: str = None
):
    """
    Broadcast message to all connected users (admin only)
    
    Args:
        message: Message to broadcast
        message_type: Type of message
        exclude_user: User ID to exclude from broadcast
        
    Returns:
        Dict: Broadcast result
    """
    try:
        broadcast_data = create_system_message(message, message_type)
        await websocket_manager.broadcast(broadcast_data, exclude_user)
        
        return {
            "success": True,
            "message": "Message broadcasted successfully",
            "stats": websocket_manager.get_connection_stats()
        }
        
    except Exception as e:
        logger.error(f"Broadcast error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.websocket("/voice/stream")
async def websocket_voice_stream_endpoint(
    websocket: WebSocket,
    user_id: str = Query(default="voice_user", description="User identifier"),
    voice: str = Query(default="alloy", description="Preferred TTS voice")
):
    """
    Real-time voice streaming endpoint for live speech-to-speech conversations
    Like ChatGPT mobile app - supports continuous audio streaming and interruptions
    """
    await websocket.accept()
    voice_session = None
    
    try:
        # Import real-time voice service
        from app.services.realtime_voice_service import realtime_voice_service
        
        # Create voice session
        voice_session = await realtime_voice_service.create_voice_session(
            user_id=user_id,
            websocket=websocket,
            voice_preference=voice
        )
        
        logger.info(f"Real-time voice session created: {voice_session.session_id}")
        
        # Main message loop for real-time audio processing
        while True:
            try:
                # Try to receive bytes first (for audio data)
                try:
                    audio_data = await websocket.receive_bytes()
                    # Process real-time audio chunk
                    await voice_session.process_audio_chunk(audio_data)
                    continue
                    
                except Exception:
                    # If bytes failed, try text (for control messages)
                    pass
                
                # Receive text/JSON messages for control
                try:
                    data = await websocket.receive_text()
                    message_data = json.loads(data)
                    message_type = message_data.get("type", "unknown")
                    
                    if message_type == "audio_chunk_base64":
                        # Handle base64 encoded audio
                        import base64
                        audio_base64 = message_data.get("audio", "")
                        audio_data = base64.b64decode(audio_base64)
                        await voice_session.process_audio_chunk(audio_data)
                    
                    elif message_type == "interrupt":
                        # User wants to interrupt AI response
                        await voice_session.handle_interrupt()
                    
                    elif message_type == "voice_command":
                        # Handle voice control commands
                        command = message_data.get("command", "")
                        if command == "start_listening":
                            voice_session.state = voice_session.state.LISTENING
                        elif command == "stop_listening":
                            voice_session.state = voice_session.state.IDLE
                        elif command == "change_voice":
                            new_voice = message_data.get("voice", "alloy")
                            voice_session.voice_preference = new_voice
                        
                        await voice_session.send_session_message({
                            "type": "command_processed",
                            "command": command,
                            "status": "success"
                        })
                    
                    elif message_type == "ping":
                        # Heartbeat/keepalive
                        await voice_session.send_session_message({
                            "type": "pong",
                            "timestamp": datetime.now().isoformat()
                        })
                    
                    else:
                        # Unknown message type
                        await voice_session.send_session_message({
                            "type": "unknown_message",
                            "received_type": message_type,
                            "message": "Unknown message type received"
                        })
                        
                except json.JSONDecodeError:
                    # Invalid JSON - might be raw audio as text
                    await voice_session.send_error_message("Invalid message format. Expected JSON or binary audio data.")
                    
            except WebSocketDisconnect:
                logger.info(f"Voice session {voice_session.session_id} disconnected by client")
                break
                
            except Exception as e:
                logger.error(f"Error in voice session {voice_session.session_id}: {str(e)}")
                if voice_session:
                    await voice_session.send_error_message(f"Session error: {str(e)}")
                else:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "error": str(e),
                        "timestamp": datetime.now().isoformat()
                    }))
    
    except Exception as e:
        logger.error(f"Failed to create voice session for user {user_id}: {str(e)}")
        try:
            await websocket.send_text(json.dumps({
                "type": "session_error",
                "error": f"Failed to initialize voice session: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }))
        except:
            pass
    
    finally:
        # Clean up voice session
        if voice_session:
            try:
                await realtime_voice_service.remove_voice_session(voice_session.session_id)
                logger.info(f"Voice session {voice_session.session_id} cleaned up")
            except Exception as e:
                logger.error(f"Error cleaning up voice session: {str(e)}")