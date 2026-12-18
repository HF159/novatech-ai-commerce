"""
Real-time Conversation WebSocket

Provides ChatGPT-style real-time updates during voice processing.
"""

import asyncio
import json
import logging
from typing import Dict, Set
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.websockets import WebSocketState

from app.models.conversation import ConversationState, ConversationStatus, AIThinkingUpdate
from app.core.auth import authenticate_websocket_user

router = APIRouter()
logger = logging.getLogger(__name__)

class ConversationConnectionManager:
    """Manages WebSocket connections for real-time conversation updates"""
    
    def __init__(self):
        # Active WebSocket connections: {user_id: websocket}
        self.active_connections: Dict[str, WebSocket] = {}
        
        # Active conversation states: {conversation_id: ConversationState}
        self.conversation_states: Dict[str, ConversationState] = {}
        
        # User to conversation mapping: {user_id: Set[conversation_id]}
        self.user_conversations: Dict[str, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
        if user_id not in self.user_conversations:
            self.user_conversations[user_id] = set()
        
        logger.info(f"User {user_id} connected to conversation WebSocket")
        
        # Send initial status
        await self.send_status_update(user_id, {
            "type": "connection_established",
            "status": "connected",
            "timestamp": datetime.now().isoformat(),
            "message": "Ready for voice conversations"
        })
    
    def disconnect(self, user_id: str):
        """Remove WebSocket connection"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        # Clean up user's conversation states
        if user_id in self.user_conversations:
            for conv_id in self.user_conversations[user_id]:
                if conv_id in self.conversation_states:
                    del self.conversation_states[conv_id]
            del self.user_conversations[user_id]
        
        logger.info(f"User {user_id} disconnected from conversation WebSocket")
    
    async def send_status_update(self, user_id: str, data: dict):
        """Send status update to specific user"""
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(json.dumps(data))
                else:
                    logger.warning(f"WebSocket for user {user_id} is not connected")
                    self.disconnect(user_id)
            except Exception as e:
                logger.error(f"Failed to send status update to {user_id}: {str(e)}")
                self.disconnect(user_id)
    
    async def send_conversation_update(self, conversation_id: str, status_data: dict):
        """Send conversation update to relevant user"""
        if conversation_id in self.conversation_states:
            conv_state = self.conversation_states[conversation_id]
            user_id = conv_state.user_id
            
            # Add conversation context to status data
            enhanced_data = {
                **status_data,
                "conversation_id": conversation_id,
                "session_id": conv_state.session_id,
                "overall_progress": conv_state.overall_progress,
                "current_status": conv_state.current_status.value,
                "timestamp": datetime.now().isoformat()
            }
            
            await self.send_status_update(user_id, enhanced_data)
    
    def create_conversation_state(self, user_id: str, conversation_id: str, session_id: str = None) -> ConversationState:
        """Create new conversation state"""
        conv_state = ConversationState(
            conversation_id=conversation_id,
            user_id=user_id,
            session_id=session_id
        )
        
        self.conversation_states[conversation_id] = conv_state
        self.user_conversations[user_id].add(conversation_id)
        
        return conv_state
    
    def get_conversation_state(self, conversation_id: str) -> ConversationState:
        """Get existing conversation state"""
        return self.conversation_states.get(conversation_id)
    
    async def update_conversation_status(
        self, 
        conversation_id: str, 
        status: ConversationStatus, 
        step: str = "", 
        progress: float = 0.0,
        additional_data: dict = None
    ):
        """Update conversation status and broadcast to user"""
        if conversation_id in self.conversation_states:
            conv_state = self.conversation_states[conversation_id]
            conv_state.update_status(status, step, progress)
            
            # Prepare status update
            status_data = {
                "type": "conversation_status",
                "status": status.value,
                "step": step,
                "progress": progress,
                "estimated_completion": conv_state.estimated_completion_time.isoformat() if conv_state.estimated_completion_time else None,
                **(additional_data or {})
            }
            
            await self.send_conversation_update(conversation_id, status_data)
    
    async def send_ai_thinking_update(
        self, 
        conversation_id: str, 
        thinking_update: AIThinkingUpdate
    ):
        """Send AI thinking progress update"""
        status_data = {
            "type": "ai_thinking",
            "thinking_phase": thinking_update.thinking_phase,
            "current_action": thinking_update.current_action,
            "progress": thinking_update.progress,
            "estimated_remaining": thinking_update.estimated_remaining,
            "functions_in_progress": thinking_update.functions_in_progress,
            "functions_completed": thinking_update.functions_completed,
            "play_thinking_sound": thinking_update.play_thinking_sound,
            "sound_type": thinking_update.sound_type
        }
        
        await self.send_conversation_update(conversation_id, status_data)
    
    async def send_error_update(self, conversation_id: str, error_message: str):
        """Send error status update"""
        if conversation_id in self.conversation_states:
            conv_state = self.conversation_states[conversation_id]
            conv_state.add_error(error_message)
            
            status_data = {
                "type": "error",
                "error_message": error_message,
                "retry_count": conv_state.retry_count,
                "can_retry": conv_state.retry_count < 3
            }
            
            await self.send_conversation_update(conversation_id, status_data)
    
    async def send_completion_update(self, conversation_id: str, response_data: dict):
        """Send conversation completion update"""
        await self.update_conversation_status(
            conversation_id, 
            ConversationStatus.COMPLETE, 
            "Conversation complete", 
            100.0,
            {
                "type": "conversation_complete",
                "response_preview": response_data.get("response_text", "")[:100] + "...",
                "has_voice_response": response_data.get("voice_response_audio") is not None,
                "processing_time": response_data.get("total_processing_time", 0),
                "functions_used": response_data.get("functions_called", [])
            }
        )

# Global connection manager
conversation_manager = ConversationConnectionManager()

@router.websocket("/conversation/{user_id}")
async def conversation_websocket(
    websocket: WebSocket, 
    user_id: str
):
    """
    WebSocket endpoint for real-time conversation updates
    
    Provides ChatGPT-style real-time feedback during voice processing:
    - Connection status
    - Audio processing progress  
    - AI thinking updates with sound cues
    - Response generation status
    - Error handling and retry options
    """
    try:
        # Connect user
        await conversation_manager.connect(websocket, user_id)
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                # Wait for messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                message_type = message.get("type")
                
                if message_type == "ping":
                    # Respond to keep-alive ping
                    await conversation_manager.send_status_update(user_id, {
                        "type": "pong",
                        "timestamp": datetime.now().isoformat()
                    })
                
                elif message_type == "start_conversation":
                    # Start new conversation
                    conversation_id = message.get("conversation_id")
                    session_id = message.get("session_id")
                    
                    conv_state = conversation_manager.create_conversation_state(
                        user_id, conversation_id, session_id
                    )
                    
                    await conversation_manager.send_status_update(user_id, {
                        "type": "conversation_started",
                        "conversation_id": conversation_id,
                        "session_id": session_id,
                        "status": "ready"
                    })
                
                elif message_type == "stop_conversation":
                    # Stop current conversation
                    conversation_id = message.get("conversation_id")
                    if conversation_id in conversation_manager.conversation_states:
                        del conversation_manager.conversation_states[conversation_id]
                        conversation_manager.user_conversations[user_id].discard(conversation_id)
                    
                    await conversation_manager.send_status_update(user_id, {
                        "type": "conversation_stopped",
                        "conversation_id": conversation_id
                    })
                
                else:
                    logger.warning(f"Unknown message type: {message_type}")
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await conversation_manager.send_status_update(user_id, {
                    "type": "error",
                    "message": "Invalid JSON message format"
                })
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {str(e)}")
                await conversation_manager.send_status_update(user_id, {
                    "type": "error", 
                    "message": "Internal server error"
                })
    
    except WebSocketDisconnect:
        logger.info(f"User {user_id} disconnected from conversation WebSocket")
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {str(e)}")
    finally:
        # Clean up connection
        conversation_manager.disconnect(user_id)

@router.websocket("/ai-thinking/{conversation_id}")
async def ai_thinking_websocket(
    websocket: WebSocket,
    conversation_id: str
):
    """
    WebSocket endpoint specifically for AI thinking updates
    
    Provides real-time AI processing feedback with sound cues:
    - Function calling progress
    - Data source access updates  
    - Thinking sound triggers
    - Estimated completion times
    """
    await websocket.accept()
    
    try:
        while True:
            # This endpoint is primarily for sending updates, not receiving
            # The conversation processing service will send updates here
            await asyncio.sleep(0.1)  # Keep connection alive
            
    except WebSocketDisconnect:
        logger.info(f"AI thinking WebSocket disconnected for conversation {conversation_id}")
    except Exception as e:
        logger.error(f"AI thinking WebSocket error: {str(e)}")

# Helper functions for other services to use

async def notify_conversation_start(user_id: str, conversation_id: str, session_id: str = None):
    """Notify that a new conversation has started"""
    conv_state = conversation_manager.create_conversation_state(user_id, conversation_id, session_id)
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.IDLE,
        "Ready for voice input",
        0.0
    )

async def notify_listening_start(conversation_id: str):
    """Notify that voice recording has started"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.LISTENING,
        "Recording voice input...",
        10.0,
        {"play_sound": "recording_start"}
    )

async def notify_audio_processing(conversation_id: str, progress: float = 0.0):
    """Notify that audio is being processed"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.PROCESSING_AUDIO,
        "Converting speech to text...",
        20.0 + (progress * 20.0),  # 20-40% progress
        {"transcription_progress": progress}
    )

async def notify_ai_thinking(conversation_id: str, thinking_update: AIThinkingUpdate):
    """Notify AI thinking progress"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.THINKING,
        thinking_update.current_action,
        40.0 + (thinking_update.progress * 30.0),  # 40-70% progress
        {"play_sound": "thinking_start" if thinking_update.progress == 0 else "thinking_loop"}
    )
    
    await conversation_manager.send_ai_thinking_update(conversation_id, thinking_update)

async def notify_response_generation(conversation_id: str, progress: float = 0.0):
    """Notify response generation progress"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.GENERATING,
        "Generating response...",
        70.0 + (progress * 15.0),  # 70-85% progress
        {"generation_progress": progress}
    )

async def notify_voice_synthesis(conversation_id: str, progress: float = 0.0):
    """Notify voice synthesis progress"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.SYNTHESIZING,
        "Converting response to speech...",
        85.0 + (progress * 10.0),  # 85-95% progress
        {"synthesis_progress": progress}
    )

async def notify_conversation_ready(conversation_id: str, response_data: dict):
    """Notify that conversation response is ready"""
    await conversation_manager.update_conversation_status(
        conversation_id,
        ConversationStatus.READY,
        "Response ready",
        95.0,
        {
            "has_voice": response_data.get("voice_response_audio") is not None,
            "response_length": len(response_data.get("response_text", "")),
            "play_sound": "thinking_end"
        }
    )

async def notify_conversation_complete(conversation_id: str, response_data: dict):
    """Notify conversation completion"""
    await conversation_manager.send_completion_update(conversation_id, response_data)

async def notify_conversation_error(conversation_id: str, error_message: str):
    """Notify conversation error"""
    await conversation_manager.send_error_update(conversation_id, error_message)