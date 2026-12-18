"""
Rate Limiting for WebSocket Connections

Prevents spam and abuse of the AI chat system.
"""

import time
import logging
from typing import Dict, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class WebSocketRateLimiter:
    """
    Rate limiter for WebSocket chat messages
    """
    
    def __init__(self):
        # User message tracking: user_id -> list of timestamps
        self.user_messages: Dict[str, List[datetime]] = {}
        
        # Connection-based tracking: connection_id -> list of timestamps
        self.connection_messages: Dict[str, List[datetime]] = {}
        
        # Rate limit settings
        self.messages_per_minute = 20  # 20 messages per minute per user
        self.messages_per_hour = 100   # 100 messages per hour per user
        self.burst_limit = 5           # 5 messages in 10 seconds
        self.burst_window = 10         # seconds
        
        # Cleanup settings
        self.cleanup_interval = 300    # 5 minutes
        self.last_cleanup = datetime.now()
    
    def is_allowed(self, user_id: str, connection_id: str = None) -> tuple[bool, str]:
        """
        Check if user is allowed to send a message
        
        Args:
            user_id: User identifier
            connection_id: Optional connection identifier
            
        Returns:
            tuple: (is_allowed, reason_if_blocked)
        """
        now = datetime.now()
        
        # Perform cleanup if needed
        if now - self.last_cleanup > timedelta(seconds=self.cleanup_interval):
            self._cleanup_old_records()
        
        # Initialize user tracking if not exists
        if user_id not in self.user_messages:
            self.user_messages[user_id] = []
        
        user_timestamps = self.user_messages[user_id]
        
        # Check burst limit (5 messages in 10 seconds)
        recent_messages = [
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < self.burst_window
        ]
        
        if len(recent_messages) >= self.burst_limit:
            return False, f"Too many messages in {self.burst_window} seconds. Please slow down."
        
        # Check per-minute limit
        minute_messages = [
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < 60
        ]
        
        if len(minute_messages) >= self.messages_per_minute:
            return False, "Too many messages per minute. Please wait before sending another message."
        
        # Check per-hour limit
        hour_messages = [
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < 3600
        ]
        
        if len(hour_messages) >= self.messages_per_hour:
            return False, "Hourly message limit reached. Please try again later."
        
        # Record this message
        self.user_messages[user_id].append(now)
        
        if connection_id:
            if connection_id not in self.connection_messages:
                self.connection_messages[connection_id] = []
            self.connection_messages[connection_id].append(now)
        
        return True, ""
    
    def get_remaining_quota(self, user_id: str) -> Dict[str, int]:
        """
        Get remaining message quota for user
        
        Args:
            user_id: User identifier
            
        Returns:
            Dict with remaining quotas
        """
        if user_id not in self.user_messages:
            return {
                "per_minute": self.messages_per_minute,
                "per_hour": self.messages_per_hour,
                "burst": self.burst_limit
            }
        
        now = datetime.now()
        user_timestamps = self.user_messages[user_id]
        
        # Count recent messages
        minute_count = len([
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < 60
        ])
        
        hour_count = len([
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < 3600
        ])
        
        burst_count = len([
            ts for ts in user_timestamps 
            if (now - ts).total_seconds() < self.burst_window
        ])
        
        return {
            "per_minute": max(0, self.messages_per_minute - minute_count),
            "per_hour": max(0, self.messages_per_hour - hour_count),
            "burst": max(0, self.burst_limit - burst_count)
        }
    
    def reset_user_limits(self, user_id: str):
        """
        Reset rate limits for a specific user (admin function)
        
        Args:
            user_id: User identifier
        """
        if user_id in self.user_messages:
            self.user_messages[user_id] = []
        
        logger.info(f"Rate limits reset for user: {user_id}")
    
    def _cleanup_old_records(self):
        """
        Clean up old message records to prevent memory leaks
        """
        cutoff_time = datetime.now() - timedelta(hours=2)
        
        # Clean user messages
        for user_id in list(self.user_messages.keys()):
            self.user_messages[user_id] = [
                ts for ts in self.user_messages[user_id]
                if ts > cutoff_time
            ]
            
            # Remove empty entries
            if not self.user_messages[user_id]:
                del self.user_messages[user_id]
        
        # Clean connection messages
        for connection_id in list(self.connection_messages.keys()):
            self.connection_messages[connection_id] = [
                ts for ts in self.connection_messages[connection_id]
                if ts > cutoff_time
            ]
            
            # Remove empty entries
            if not self.connection_messages[connection_id]:
                del self.connection_messages[connection_id]
        
        self.last_cleanup = datetime.now()
        logger.debug("Rate limiter cleanup completed")
    
    def get_stats(self) -> Dict[str, any]:
        """
        Get rate limiter statistics
        
        Returns:
            Dict with current statistics
        """
        return {
            "active_users": len(self.user_messages),
            "active_connections": len(self.connection_messages),
            "total_tracked_messages": sum(len(msgs) for msgs in self.user_messages.values()),
            "settings": {
                "messages_per_minute": self.messages_per_minute,
                "messages_per_hour": self.messages_per_hour,
                "burst_limit": self.burst_limit,
                "burst_window": self.burst_window
            }
        }

# Global rate limiter instance
websocket_rate_limiter = WebSocketRateLimiter()