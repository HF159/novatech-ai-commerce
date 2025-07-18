"""
WebSocket Connection Manager

Manages real-time WebSocket connections for AI chat widget.
Handles connection lifecycle, message routing, and session management.
"""

import json
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from fastapi import WebSocket, WebSocketDisconnect
from enum import Enum

from app.config.settings_simple import settings
from app.models.conversation import SessionContext, ChatMessage, MessageRole
from app.models.user import UserProfile
from app.core.auth import WebSocketAuth, AuthenticationError, auth_service
from app.config.database import get_mongodb
from app.core.websocket_circuit_breaker import websocket_circuit_breaker

logger = logging.getLogger(__name__)

class ConnectionStatus(str, Enum):
    """WebSocket connection status"""
    CONNECTING = "connecting"
    CONNECTED = "connected"
    AUTHENTICATED = "authenticated"
    DISCONNECTED = "disconnected"
    ERROR = "error"

class MessageType(str, Enum):
    """WebSocket message types"""
    CHAT = "chat"
    TYPING = "typing"
    SYSTEM = "system"
    ERROR = "error"
    HEARTBEAT = "heartbeat"
    AUTH = "auth"

class WebSocketConnection:
    """
    Individual WebSocket connection wrapper
    """
    
    def __init__(self, websocket: WebSocket, connection_id: str):
        self.websocket = websocket
        self.connection_id = connection_id
        self.user_id: Optional[str] = None
        self.status = ConnectionStatus.CONNECTING
        self.session_context: Optional[SessionContext] = None
        self.last_activity = datetime.now()
        self.created_at = datetime.now()
        
        # Connection metadata
        self.client_ip: Optional[str] = None
        self.user_agent: Optional[str] = None
        
        # Message tracking
        self.messages_sent = 0
        self.messages_received = 0
    
    async def send_message(self, message: Dict[str, Any]):
        """Send message to WebSocket client"""
        try:
            await self.websocket.send_text(json.dumps(message))
            self.messages_sent += 1
            self.last_activity = datetime.now()
            
            # Record success with circuit breaker
            websocket_circuit_breaker.record_success(self.connection_id)
            
        except Exception as e:
            logger.error(f"Failed to send message to {self.connection_id}: {str(e)}")
            self.status = ConnectionStatus.ERROR
            
            # Record error with circuit breaker
            should_terminate = websocket_circuit_breaker.record_error(self.connection_id, "send_message")
            if should_terminate:
                raise ConnectionError(f"Connection {self.connection_id} terminated due to excessive errors")
    
    async def receive_message(self) -> Dict[str, Any]:
        """Receive and parse message from WebSocket client"""
        try:
            data = await self.websocket.receive_text()
            message = json.loads(data)
            self.messages_received += 1
            self.last_activity = datetime.now()
            
            # Record success with circuit breaker
            websocket_circuit_breaker.record_success(self.connection_id)
            
            return message
        except json.JSONDecodeError:
            # Record error with circuit breaker
            should_terminate = websocket_circuit_breaker.record_error(self.connection_id, "json_decode")
            if should_terminate:
                raise ConnectionError(f"Connection {self.connection_id} terminated due to excessive JSON errors")
            raise ValueError("Invalid JSON message")
        except Exception as e:
            logger.error(f"Failed to receive message from {self.connection_id}: {str(e)}")
            # Record error with circuit breaker
            should_terminate = websocket_circuit_breaker.record_error(self.connection_id, "receive_message")
            if should_terminate:
                raise ConnectionError(f"Connection {self.connection_id} terminated due to excessive errors")
            raise
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if connection has expired due to inactivity"""
        return datetime.now() - self.last_activity > timedelta(minutes=timeout_minutes)
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get connection information for monitoring"""
        return {
            "connection_id": self.connection_id,
            "user_id": self.user_id,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "messages_sent": self.messages_sent,
            "messages_received": self.messages_received,
            "client_ip": self.client_ip,
            "user_agent": self.user_agent
        }

class WebSocketManager:
    """
    Central WebSocket connection manager
    """
    
    def __init__(self):
        # Active connections
        self.connections: Dict[str, WebSocketConnection] = {}
        self.user_connections: Dict[str, Set[str]] = {}  # user_id -> connection_ids
        
        # Session management
        self.user_sessions: Dict[str, SessionContext] = {}
        
        # Statistics
        self.total_connections = 0
        self.total_messages = 0
        
        # Cleanup task
        self._cleanup_task: Optional[asyncio.Task] = None
        self._running = False
    
    async def start(self):
        """Start the WebSocket manager"""
        self._running = True
        self._cleanup_task = asyncio.create_task(self._cleanup_expired_connections())
        logger.info("WebSocket manager started")
    
    async def stop(self):
        """Stop the WebSocket manager"""
        self._running = False
        if self._cleanup_task:
            self._cleanup_task.cancel()
        
        # Disconnect all connections
        for connection in list(self.connections.values()):
            await self.disconnect(connection.connection_id)
        
        logger.info("WebSocket manager stopped")
    
    async def connect(self, websocket: WebSocket, connection_id: str) -> WebSocketConnection:
        """
        Accept new WebSocket connection
        
        Args:
            websocket: FastAPI WebSocket instance
            connection_id: Unique connection identifier
            
        Returns:
            WebSocketConnection: Connection wrapper
        """
        # Extract client information before accepting
        client_ip = websocket.client.host if websocket.client else "unknown"
        
        # Check circuit breaker before accepting connection
        can_connect, reason = websocket_circuit_breaker.can_connect(client_ip)
        if not can_connect:
            logger.warning(f"Connection rejected for {client_ip}: {reason}")
            await websocket.close(code=1008, reason=reason)
            raise ConnectionError(f"Connection rejected: {reason}")
        
        await websocket.accept()
        
        connection = WebSocketConnection(websocket, connection_id)
        
        # Set client information
        connection.client_ip = client_ip
        connection.user_agent = websocket.headers.get("user-agent")
        
        self.connections[connection_id] = connection
        connection.status = ConnectionStatus.CONNECTED
        
        self.total_connections += 1
        
        # Register with circuit breaker
        websocket_circuit_breaker.register_connection(connection_id, client_ip)
        
        logger.info(f"WebSocket connected: {connection_id} from {client_ip}")
        
        return connection
    
    async def authenticate(self, connection_id: str, token: str, use_lightweight: bool = False) -> bool:
        """
        Authenticate WebSocket connection
        
        Args:
            connection_id: Connection identifier
            token: JWT authentication token
            use_lightweight: Use lightweight authentication (no Laravel API calls)
            
        Returns:
            bool: True if authentication successful
        """
        if connection_id not in self.connections:
            return False
        
        connection = self.connections[connection_id]
        
        try:
            # Choose authentication method
            if use_lightweight:
                # Use lightweight authentication to avoid Laravel API calls
                token_data = await auth_service.authenticate_websocket_lightweight(token)
            else:
                # Use full authentication with Laravel API
                token_data = await WebSocketAuth.authenticate(token)
            
            # Set user information
            connection.user_id = token_data.user_id
            connection.status = ConnectionStatus.AUTHENTICATED
            
            # Add to user connections
            if token_data.user_id not in self.user_connections:
                self.user_connections[token_data.user_id] = set()
            self.user_connections[token_data.user_id].add(connection_id)
            
            # Create or restore session context
            await self._create_session_context(connection, token_data.user_id, token)
            
            logger.info(f"WebSocket authenticated: {connection_id} for user {token_data.user_id} (lightweight: {use_lightweight})")
            
            return True
            
        except AuthenticationError as e:
            logger.warning(f"WebSocket authentication failed for {connection_id}: {str(e)}")
            connection.status = ConnectionStatus.ERROR
            return False
    
    async def disconnect(self, connection_id: str):
        """
        Disconnect WebSocket connection
        
        Args:
            connection_id: Connection identifier
        """
        if connection_id not in self.connections:
            return
        
        connection = self.connections[connection_id]
        
        # Remove from user connections
        if connection.user_id and connection.user_id in self.user_connections:
            self.user_connections[connection.user_id].discard(connection_id)
            if not self.user_connections[connection.user_id]:
                del self.user_connections[connection.user_id]
        
        # Save session if exists
        if connection.session_context:
            await self._save_session_context(connection.session_context)
        
        # Close WebSocket
        try:
            await connection.websocket.close()
        except Exception:
            pass  # Connection might already be closed
        
        # Remove from connections
        del self.connections[connection_id]
        connection.status = ConnectionStatus.DISCONNECTED
        
        # Remove from circuit breaker
        websocket_circuit_breaker.remove_connection(connection_id)
        
        logger.info(f"WebSocket disconnected: {connection_id}")
    
    async def send_to_user(self, user_id: str, message: Dict[str, Any]) -> int:
        """
        Send message to all connections for a user
        
        Args:
            user_id: User identifier
            message: Message to send
            
        Returns:
            int: Number of connections message was sent to
        """
        if user_id not in self.user_connections:
            return 0
        
        sent_count = 0
        connection_ids = list(self.user_connections[user_id])
        
        for connection_id in connection_ids:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                if connection.status == ConnectionStatus.AUTHENTICATED:
                    try:
                        await connection.send_message(message)
                        sent_count += 1
                    except Exception as e:
                        logger.error(f"Failed to send to connection {connection_id}: {str(e)}")
                        await self.disconnect(connection_id)
        
        self.total_messages += sent_count
        return sent_count
    
    async def send_to_connection(self, connection_id: str, message: Dict[str, Any]) -> bool:
        """
        Send message to specific connection
        
        Args:
            connection_id: Connection identifier
            message: Message to send
            
        Returns:
            bool: True if message sent successfully
        """
        if connection_id not in self.connections:
            return False
        
        connection = self.connections[connection_id]
        
        try:
            await connection.send_message(message)
            self.total_messages += 1
            return True
        except Exception as e:
            logger.error(f"Failed to send to connection {connection_id}: {str(e)}")
            await self.disconnect(connection_id)
            return False
    
    async def broadcast(self, message: Dict[str, Any], exclude_user: Optional[str] = None):
        """
        Broadcast message to all authenticated connections
        
        Args:
            message: Message to broadcast
            exclude_user: User ID to exclude from broadcast
        """
        sent_count = 0
        
        for connection in list(self.connections.values()):
            if (connection.status == ConnectionStatus.AUTHENTICATED and 
                connection.user_id != exclude_user):
                try:
                    await connection.send_message(message)
                    sent_count += 1
                except Exception as e:
                    logger.error(f"Broadcast failed to {connection.connection_id}: {str(e)}")
                    await self.disconnect(connection.connection_id)
        
        self.total_messages += sent_count
        logger.info(f"Broadcast sent to {sent_count} connections")
    
    async def get_user_session(self, user_id: str) -> Optional[SessionContext]:
        """
        Get session context for user
        
        Args:
            user_id: User identifier
            
        Returns:
            Optional[SessionContext]: Session context if exists
        """
        return self.user_sessions.get(user_id)
    
    async def update_user_session(self, user_id: str, session_context: SessionContext):
        """
        Update session context for user
        
        Args:
            user_id: User identifier
            session_context: Updated session context
        """
        self.user_sessions[user_id] = session_context
        
        # Update in connections
        if user_id in self.user_connections:
            for connection_id in self.user_connections[user_id]:
                if connection_id in self.connections:
                    self.connections[connection_id].session_context = session_context
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """
        Get WebSocket connection statistics
        
        Returns:
            Dict: Connection statistics
        """
        active_connections = len(self.connections)
        authenticated_connections = sum(
            1 for conn in self.connections.values() 
            if conn.status == ConnectionStatus.AUTHENTICATED
        )
        unique_users = len(self.user_connections)
        
        return {
            "active_connections": active_connections,
            "authenticated_connections": authenticated_connections,
            "unique_users": unique_users,
            "total_connections": self.total_connections,
            "total_messages": self.total_messages,
            "max_connections": settings.MAX_WEBSOCKET_CONNECTIONS
        }
    
    def get_user_connections(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get connection information for a specific user
        
        Args:
            user_id: User identifier
            
        Returns:
            List[Dict]: Connection information
        """
        if user_id not in self.user_connections:
            return []
        
        connections_info = []
        for connection_id in self.user_connections[user_id]:
            if connection_id in self.connections:
                connection = self.connections[connection_id]
                connections_info.append(connection.get_connection_info())
        
        return connections_info
    
    async def _create_session_context(self, connection: WebSocketConnection, user_id: str, jwt_token: str):
        """
        Create or restore session context for user
        
        Args:
            connection: WebSocket connection
            user_id: User identifier
            jwt_token: JWT authentication token
        """
        # Check if user already has active session
        if user_id in self.user_sessions:
            connection.session_context = self.user_sessions[user_id]
            connection.session_context.is_active = True
            connection.session_context.last_activity = datetime.now()
            connection.session_context.jwt_token = jwt_token  # Update token
        else:
            # Create new session context
            session_context = SessionContext(
                user_id=user_id,
                is_active=True,
                jwt_token=jwt_token
            )
            
            self.user_sessions[user_id] = session_context
            connection.session_context = session_context
    
    async def _save_session_context(self, session_context: SessionContext):
        """
        Save session context to MongoDB
        
        Args:
            session_context: Session context to save
        """
        try:
            mongodb = await get_mongodb()
            
            session_data = session_context.dict()
            session_data["updated_at"] = datetime.now()
            
            await mongodb.user_sessions.update_one(
                {"user_id": session_context.user_id},
                {"$set": session_data},
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to save session context: {str(e)}")
    
    async def _cleanup_expired_connections(self):
        """
        Periodic cleanup of expired connections
        """
        while self._running:
            try:
                expired_connections = []
                
                for connection_id, connection in self.connections.items():
                    if connection.is_expired(settings.WEBSOCKET_TIMEOUT):
                        expired_connections.append(connection_id)
                
                for connection_id in expired_connections:
                    logger.info(f"Cleaning up expired connection: {connection_id}")
                    await self.disconnect(connection_id)
                
                # Clean up inactive sessions
                await self._cleanup_inactive_sessions()
                
                # Clean up circuit breaker
                websocket_circuit_breaker.cleanup_expired_blocks()
                
                # Wait before next cleanup
                await asyncio.sleep(60)  # Run every minute
                
            except Exception as e:
                logger.error(f"Error in connection cleanup: {str(e)}")
                await asyncio.sleep(60)
    
    async def _cleanup_inactive_sessions(self):
        """
        Clean up inactive user sessions
        """
        inactive_users = []
        
        for user_id, session in self.user_sessions.items():
            if (user_id not in self.user_connections and 
                datetime.now() - session.last_activity > timedelta(minutes=30)):
                inactive_users.append(user_id)
        
        for user_id in inactive_users:
            session = self.user_sessions[user_id]
            await self._save_session_context(session)
            del self.user_sessions[user_id]
            logger.info(f"Cleaned up inactive session for user: {user_id}")

# Global WebSocket manager instance
websocket_manager = WebSocketManager()

# Utility functions for message formatting

def create_message(message_type: MessageType, content: Any, **kwargs) -> Dict[str, Any]:
    """
    Create formatted WebSocket message
    
    Args:
        message_type: Type of message
        content: Message content
        **kwargs: Additional message data
        
    Returns:
        Dict: Formatted message
    """
    message = {
        "type": message_type.value,
        "content": content,
        "timestamp": datetime.now().isoformat(),
        **kwargs
    }
    
    return message

def create_chat_message(content: str, recommendations: List[Dict] = None, **kwargs) -> Dict[str, Any]:
    """
    Create chat message for AI responses
    
    Args:
        content: Chat message content
        recommendations: Product recommendations
        **kwargs: Additional data
        
    Returns:
        Dict: Formatted chat message
    """
    return create_message(
        MessageType.CHAT,
        content,
        recommendations=recommendations or [],
        **kwargs
    )

def create_error_message(error: str, error_code: str = "GENERAL_ERROR") -> Dict[str, Any]:
    """
    Create error message
    
    Args:
        error: Error description
        error_code: Error code
        
    Returns:
        Dict: Formatted error message
    """
    return create_message(
        MessageType.ERROR,
        error,
        error_code=error_code
    )

def create_system_message(message: str, system_type: str = "info") -> Dict[str, Any]:
    """
    Create system message
    
    Args:
        message: System message content
        system_type: Type of system message (info, warning, success)
        
    Returns:
        Dict: Formatted system message
    """
    return create_message(
        MessageType.SYSTEM,
        message,
        system_type=system_type
    )