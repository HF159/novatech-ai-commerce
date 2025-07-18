"""
WebSocket Circuit Breaker and Rate Limiter

Prevents infinite error loops and port blocking by implementing
circuit breaker patterns and connection rate limiting.
"""

import time
import logging
from typing import Dict, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class CircuitState(str, Enum):
    """Circuit breaker states"""
    CLOSED = "closed"        # Normal operation
    OPEN = "open"           # Failing, reject connections
    HALF_OPEN = "half_open" # Testing if service recovered


@dataclass
class ConnectionMetrics:
    """Connection metrics for rate limiting"""
    connection_id: str
    user_id: Optional[str]
    errors_count: int = 0
    last_error_time: Optional[datetime] = None
    connection_time: datetime = None
    is_blocked: bool = False
    block_until: Optional[datetime] = None
    
    def __post_init__(self):
        if self.connection_time is None:
            self.connection_time = datetime.now()


class WebSocketCircuitBreaker:
    """
    Circuit breaker for WebSocket connections to prevent infinite error loops
    and port blocking issues.
    """
    
    def __init__(self, 
                 failure_threshold: int = 5,
                 timeout_seconds: int = 60,
                 half_open_max_calls: int = 3):
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.half_open_max_calls = half_open_max_calls
        
        # Circuit breaker state
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.half_open_calls = 0
        
        # Connection tracking
        self.connections: Dict[str, ConnectionMetrics] = {}
        self.blocked_ips: Set[str] = set()
        self.blocked_users: Set[str] = set()
        
        # Rate limiting
        self.max_connections_per_ip = 10
        self.max_errors_per_minute = 20
        self.connection_ban_duration = timedelta(minutes=5)
        
        logger.info(f"WebSocket Circuit Breaker initialized: "
                   f"failure_threshold={failure_threshold}, "
                   f"timeout={timeout_seconds}s")
    
    def can_connect(self, client_ip: str, user_id: Optional[str] = None) -> tuple[bool, str]:
        """
        Check if a new connection should be allowed
        
        Args:
            client_ip: Client IP address
            user_id: Optional user identifier
            
        Returns:
            tuple: (allowed, reason)
        """
        # Check circuit breaker state
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitState.HALF_OPEN
                self.half_open_calls = 0
                logger.info("Circuit breaker moving to HALF_OPEN state")
            else:
                return False, "Service temporarily unavailable due to errors"
        
        # Check IP blocking
        if client_ip in self.blocked_ips:
            return False, "IP address temporarily blocked"
        
        # Check user blocking
        if user_id and user_id in self.blocked_users:
            return False, "User temporarily blocked"
        
        # Check connection limits per IP
        ip_connections = sum(1 for metrics in self.connections.values() 
                           if metrics.connection_id.startswith(client_ip))
        
        if ip_connections >= self.max_connections_per_ip:
            return False, f"Too many connections from IP (limit: {self.max_connections_per_ip})"
        
        # Check if in half-open state
        if self.state == CircuitState.HALF_OPEN:
            if self.half_open_calls >= self.half_open_max_calls:
                return False, "Service testing capacity reached"
            self.half_open_calls += 1
        
        return True, "Connection allowed"
    
    def register_connection(self, connection_id: str, client_ip: str, user_id: Optional[str] = None):
        """
        Register a new WebSocket connection
        
        Args:
            connection_id: Unique connection identifier
            client_ip: Client IP address
            user_id: Optional user identifier
        """
        self.connections[connection_id] = ConnectionMetrics(
            connection_id=connection_id,
            user_id=user_id
        )
        
        logger.debug(f"Registered connection: {connection_id} from {client_ip}")
    
    def record_error(self, connection_id: str, error_type: str = "general") -> bool:
        """
        Record an error for a connection
        
        Args:
            connection_id: Connection identifier
            error_type: Type of error
            
        Returns:
            bool: True if connection should be terminated
        """
        if connection_id not in self.connections:
            return False
        
        metrics = self.connections[connection_id]
        metrics.errors_count += 1
        metrics.last_error_time = datetime.now()
        
        # Check if connection should be blocked
        if metrics.errors_count >= self.failure_threshold:
            self._block_connection(connection_id)
            
            # Update circuit breaker
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            
            if self.failure_count >= self.failure_threshold:
                self._open_circuit()
            
            logger.warning(f"Connection {connection_id} blocked after {metrics.errors_count} errors")
            return True
        
        # Check error rate
        if self._is_error_rate_exceeded(connection_id):
            self._block_connection(connection_id)
            logger.warning(f"Connection {connection_id} blocked due to high error rate")
            return True
        
        return False
    
    def record_success(self, connection_id: str):
        """
        Record a successful operation for a connection
        
        Args:
            connection_id: Connection identifier
        """
        if connection_id not in self.connections:
            return
        
        # Reset connection error count on success
        self.connections[connection_id].errors_count = 0
        
        # Handle circuit breaker state
        if self.state == CircuitState.HALF_OPEN:
            self.failure_count = 0
            self.state = CircuitState.CLOSED
            logger.info("Circuit breaker reset to CLOSED state")
    
    def remove_connection(self, connection_id: str):
        """
        Remove a connection from tracking
        
        Args:
            connection_id: Connection identifier
        """
        if connection_id in self.connections:
            del self.connections[connection_id]
            logger.debug(f"Removed connection: {connection_id}")
    
    def is_connection_blocked(self, connection_id: str) -> bool:
        """
        Check if a connection is blocked
        
        Args:
            connection_id: Connection identifier
            
        Returns:
            bool: True if connection is blocked
        """
        if connection_id not in self.connections:
            return False
        
        metrics = self.connections[connection_id]
        
        # Check if block expired
        if metrics.is_blocked and metrics.block_until:
            if datetime.now() > metrics.block_until:
                metrics.is_blocked = False
                metrics.block_until = None
                logger.info(f"Connection {connection_id} unblocked")
        
        return metrics.is_blocked
    
    def get_connection_stats(self) -> Dict:
        """
        Get circuit breaker and connection statistics
        
        Returns:
            Dict: Statistics
        """
        active_connections = len(self.connections)
        blocked_connections = sum(1 for m in self.connections.values() if m.is_blocked)
        total_errors = sum(m.errors_count for m in self.connections.values())
        
        return {
            "circuit_state": self.state.value,
            "active_connections": active_connections,
            "blocked_connections": blocked_connections,
            "total_errors": total_errors,
            "failure_count": self.failure_count,
            "blocked_ips": len(self.blocked_ips),
            "blocked_users": len(self.blocked_users),
            "last_failure": self.last_failure_time.isoformat() if self.last_failure_time else None
        }
    
    def cleanup_expired_blocks(self):
        """Clean up expired blocks and connections"""
        current_time = datetime.now()
        
        # Clean up expired connection blocks
        for connection_id, metrics in list(self.connections.items()):
            if metrics.is_blocked and metrics.block_until and current_time > metrics.block_until:
                metrics.is_blocked = False
                metrics.block_until = None
                logger.info(f"Expired block removed for connection: {connection_id}")
        
        # Clean up old connections (older than 1 hour)
        expired_connections = [
            conn_id for conn_id, metrics in self.connections.items()
            if current_time - metrics.connection_time > timedelta(hours=1)
        ]
        
        for conn_id in expired_connections:
            del self.connections[conn_id]
            logger.debug(f"Cleaned up expired connection: {conn_id}")
    
    def _block_connection(self, connection_id: str):
        """Block a connection temporarily"""
        if connection_id in self.connections:
            metrics = self.connections[connection_id]
            metrics.is_blocked = True
            metrics.block_until = datetime.now() + self.connection_ban_duration
    
    def _open_circuit(self):
        """Open the circuit breaker"""
        self.state = CircuitState.OPEN
        self.last_failure_time = datetime.now()
        logger.error("Circuit breaker OPENED - rejecting new connections")
    
    def _should_attempt_reset(self) -> bool:
        """Check if circuit breaker should attempt reset"""
        if not self.last_failure_time:
            return True
        
        return datetime.now() - self.last_failure_time > timedelta(seconds=self.timeout_seconds)
    
    def _is_error_rate_exceeded(self, connection_id: str) -> bool:
        """Check if error rate is exceeded for a connection"""
        if connection_id not in self.connections:
            return False
        
        metrics = self.connections[connection_id]
        if not metrics.last_error_time:
            return False
        
        # Check errors in last minute
        one_minute_ago = datetime.now() - timedelta(minutes=1)
        if metrics.last_error_time < one_minute_ago:
            return False
        
        return metrics.errors_count >= self.max_errors_per_minute


# Global circuit breaker instance
websocket_circuit_breaker = WebSocketCircuitBreaker()