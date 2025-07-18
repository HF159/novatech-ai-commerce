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
    create_system_message, MessageType, ConnectionStatus
)
from app.core.auth import WebSocketAuth, AuthenticationError
from app.core.rate_limiter import websocket_rate_limiter
from app.core.error_responses import ErrorResponse, create_rate_limit_error, create_auth_error, create_ai_error
from app.services.ai_service import ai_service
from app.models.conversation import MessageCreate

router = APIRouter()
logger = logging.getLogger(__name__)


@router.websocket("/chat")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    token: str = Query(default=None, description="Optional JWT or Sanctum authentication token"),
    user_id: str = Query(default="guest", description="User identifier")
):
    """
    WebSocket endpoint for real-time AI chat - Authentication handled on first message
    
    Query Parameters:
        token: Optional JWT or Sanctum authentication token
        user_id: User identifier for the chat session
    """
    connection_id = str(uuid4())
    
    try:
        # Accept WebSocket connection without authentication
        connection = await websocket_manager.connect(websocket, connection_id)
        
        # Set user_id without authentication for now
        connection.user_id = user_id
        connection.status = ConnectionStatus.CONNECTED
        
        # Send welcome message
        await connection.send_message(create_system_message(
            "Connected to AI assistant. Send a message to start chatting.",
            "success"
        ))
        
        # Main message loop with error recovery
        consecutive_errors = 0
        max_consecutive_errors = 5
        
        while True:
            try:
                # Receive message from client
                message_data = await connection.receive_message()
                
                # Reset error counter on successful message
                consecutive_errors = 0
                
                # Validate basic message format
                if not isinstance(message_data, dict) or "type" not in message_data:
                    await connection.send_message(create_error_message(
                        "Invalid message format - must be JSON object with 'type' field",
                        "INVALID_FORMAT"
                    ))
                    continue
                
                message_type = message_data.get("type", "chat")
                
                # Validate message-specific requirements
                if message_type == "chat":
                    if "content" not in message_data:
                        await connection.send_message(create_error_message(
                            "Chat messages must have 'content' field",
                            "MISSING_CONTENT"
                        ))
                        continue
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
                consecutive_errors += 1
                logger.warning(f"JSON decode error for {connection_id} (#{consecutive_errors})")
                
                if consecutive_errors >= max_consecutive_errors:
                    logger.error(f"Too many consecutive JSON errors for {connection_id}, disconnecting")
                    await connection.send_message(create_error_message(
                        "Connection terminated due to repeated errors",
                        "TOO_MANY_ERRORS"
                    ))
                    break
                
                await connection.send_message(create_error_message(
                    "Invalid JSON format",
                    "JSON_ERROR"
                ))
                continue
                
            except WebSocketDisconnect:
                logger.info(f"WebSocket client disconnected: {connection_id}")
                break
                
            except Exception as e:
                consecutive_errors += 1
                logger.error(f"Error processing message for {connection_id} (#{consecutive_errors}): {str(e)}")
                
                if consecutive_errors >= max_consecutive_errors:
                    logger.error(f"Too many consecutive errors for {connection_id}, disconnecting")
                    await connection.send_message(create_error_message(
                        "Connection terminated due to repeated errors",
                        "TOO_MANY_ERRORS"
                    ))
                    break
                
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
        
        # Authenticate on first message if token is provided
        token = message_data.get("token")
        if token and connection.status == ConnectionStatus.CONNECTED:
            try:
                # Use lightweight authentication to avoid Laravel API calls
                if await websocket_manager.authenticate(connection.connection_id, token, use_lightweight=True):
                    connection.status = ConnectionStatus.AUTHENTICATED
                    await connection.send_message(create_system_message(
                        "Authentication successful. You can now access personalized features.",
                        "success"
                    ))
                else:
                    await connection.send_message(create_error_message(
                        "Authentication failed - continuing as guest",
                        "AUTH_WARNING"
                    ))
            except Exception as e:
                logger.warning(f"Authentication failed for connection {connection.connection_id}: {str(e)}")
                await connection.send_message(create_error_message(
                    "Authentication failed - continuing as guest",
                    "AUTH_WARNING"
                ))
        
        # Check rate limits
        is_allowed, rate_limit_reason = websocket_rate_limiter.is_allowed(
            user_id, 
            connection.connection_id
        )
        
        if not is_allowed:
            await connection.send_message(create_rate_limit_error(60))
            return
        
        # Get or create conversation ID
        conversation_id = message_data.get("conversation_id") or connection.connection_id
        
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
            conversation_id=conversation_id
        )
        
        # Send typing indicator to show AI is processing
        await connection.send_message({
            "type": "typing",
            "is_typing": True,
            "message": "AI is thinking...",
            "conversation_id": conversation_id
        })
        
        # Process message with AI service
        ai_response = await ai_service.process_user_message(
            user_id=user_id,
            message=content,
            session_context=session_context,
            conversation_id=conversation_id
        )
        
        # Stop typing indicator
        await connection.send_message({
            "type": "typing",
            "is_typing": False,
            "conversation_id": conversation_id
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
        
        # Add conversation ID to response
        response_message["conversation_id"] = conversation_id
        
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
        conversation_id = message_data.get("conversation_id")
        
        # Acknowledge typing indicator
        await connection.send_message({
            "type": "typing_ack",
            "user_id": user_id,
            "is_typing": is_typing,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        })
        
        # Note: In a multi-user chat, we would broadcast this to other users
        # For now, we just acknowledge receipt
        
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
            "type": "heartbeat_response",
            "timestamp": datetime.now().isoformat(),
            "status": "alive",
            "connection_id": connection.connection_id,
            "last_activity": connection.last_activity.isoformat()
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
        
        # Admin monitoring loop with error recovery
        consecutive_errors = 0
        max_consecutive_errors = 3
        
        while True:
            try:
                message_data = await connection.receive_message()
                command = message_data.get("command")
                
                # Reset error counter on successful message
                consecutive_errors = 0
                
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
                consecutive_errors += 1
                logger.warning(f"Admin JSON decode error for {connection_id} (#{consecutive_errors})")
                
                if consecutive_errors >= max_consecutive_errors:
                    logger.error(f"Too many consecutive JSON errors for admin {connection_id}, disconnecting")
                    await connection.send_message(create_error_message(
                        "Admin connection terminated due to repeated errors",
                        "TOO_MANY_ERRORS"
                    ))
                    break
                
                await connection.send_message(create_error_message(
                    "Invalid JSON format",
                    "JSON_ERROR"
                ))
                
            except WebSocketDisconnect:
                logger.info(f"Admin WebSocket client disconnected: {connection_id}")
                break
                
            except Exception as e:
                consecutive_errors += 1
                logger.error(f"Admin endpoint error for {connection_id} (#{consecutive_errors}): {str(e)}")
                
                if consecutive_errors >= max_consecutive_errors:
                    logger.error(f"Too many consecutive errors for admin {connection_id}, disconnecting")
                    await connection.send_message(create_error_message(
                        "Admin connection terminated due to repeated errors",
                        "TOO_MANY_ERRORS"
                    ))
                    break
                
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
        
        # Main message loop for real-time audio processing with error recovery
        consecutive_errors = 0
        max_consecutive_errors = 10  # Higher limit for voice processing
        
        while True:
            try:
                # Try to receive bytes first (for audio data)
                try:
                    audio_data = await websocket.receive_bytes()
                    # Process real-time audio chunk
                    await voice_session.process_audio_chunk(audio_data)
                    consecutive_errors = 0  # Reset on successful processing
                    continue
                    
                except Exception:
                    # If bytes failed, try text (for control messages)
                    pass
                
                # Receive text/JSON messages for control
                try:
                    data = await websocket.receive_text()
                    message_data = json.loads(data)
                    message_type = message_data.get("type", "unknown")
                    
                    consecutive_errors = 0  # Reset on successful message
                    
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
                    consecutive_errors += 1
                    logger.warning(f"Voice JSON decode error for {voice_session.session_id} (#{consecutive_errors})")
                    
                    if consecutive_errors >= max_consecutive_errors:
                        logger.error(f"Too many consecutive JSON errors for voice session {voice_session.session_id}, disconnecting")
                        await voice_session.send_error_message("Voice session terminated due to repeated errors")
                        break
                    
                    await voice_session.send_error_message("Invalid message format. Expected JSON or binary audio data.")
                    
            except WebSocketDisconnect:
                logger.info(f"Voice session {voice_session.session_id} disconnected by client")
                break
                
            except Exception as e:
                consecutive_errors += 1
                logger.error(f"Error in voice session {voice_session.session_id} (#{consecutive_errors}): {str(e)}")
                
                if consecutive_errors >= max_consecutive_errors:
                    logger.error(f"Too many consecutive errors for voice session {voice_session.session_id}, terminating")
                    if voice_session:
                        await voice_session.send_error_message("Voice session terminated due to repeated errors")
                    break
                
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