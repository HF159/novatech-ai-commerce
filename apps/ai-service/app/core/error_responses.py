"""
Standardized Error Response System

Provides consistent error responses for the frontend chatbot.
"""

from typing import Dict, Any, Optional
from enum import Enum
from datetime import datetime

class ErrorCode(str, Enum):
    """Standardized error codes for frontend handling"""
    
    # Authentication errors
    AUTH_REQUIRED = "AUTH_REQUIRED"
    AUTH_INVALID = "AUTH_INVALID"
    AUTH_EXPIRED = "AUTH_EXPIRED"
    
    # Rate limiting
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    
    # Input validation
    EMPTY_MESSAGE = "EMPTY_MESSAGE"
    INVALID_FORMAT = "INVALID_FORMAT"
    MESSAGE_TOO_LONG = "MESSAGE_TOO_LONG"
    
    # AI Service errors
    AI_SERVICE_ERROR = "AI_SERVICE_ERROR"
    AI_TIMEOUT = "AI_TIMEOUT"
    AI_OVERLOADED = "AI_OVERLOADED"
    
    # Laravel API errors
    LARAVEL_API_ERROR = "LARAVEL_API_ERROR"
    LARAVEL_UNAVAILABLE = "LARAVEL_UNAVAILABLE"
    
    # Database errors
    DATABASE_ERROR = "DATABASE_ERROR"
    
    # General errors
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    UNKNOWN_COMMAND = "UNKNOWN_COMMAND"

class ErrorSeverity(str, Enum):
    """Error severity levels"""
    LOW = "low"           # User can continue, minor issue
    MEDIUM = "medium"     # User should retry, temporary issue
    HIGH = "high"         # User needs to take action
    CRITICAL = "critical" # Service is down, user should wait

class ErrorResponse:
    """Standardized error response creator"""
    
    @staticmethod
    def create_error_response(
        error_code: ErrorCode,
        message: str,
        severity: ErrorSeverity = ErrorSeverity.MEDIUM,
        details: Optional[Dict[str, Any]] = None,
        retry_after: Optional[int] = None,
        user_action: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create standardized error response
        
        Args:
            error_code: Standardized error code
            message: Human-readable error message
            severity: Error severity level
            details: Additional error details
            retry_after: Seconds to wait before retry
            user_action: Suggested action for user
            
        Returns:
            Dict: Standardized error response
        """
        response = {
            "type": "error",
            "error_code": error_code.value,
            "message": message,
            "severity": severity.value,
            "timestamp": datetime.now().isoformat(),
            "can_retry": severity in [ErrorSeverity.LOW, ErrorSeverity.MEDIUM]
        }
        
        if details:
            response["details"] = details
        
        if retry_after:
            response["retry_after"] = retry_after
        
        if user_action:
            response["user_action"] = user_action
        
        return response
    
    @staticmethod
    def authentication_required() -> Dict[str, Any]:
        """User needs to authenticate"""
        return ErrorResponse.create_error_response(
            ErrorCode.AUTH_REQUIRED,
            "Please log in to continue using the AI assistant",
            ErrorSeverity.HIGH,
            user_action="Please refresh the page and log in again"
        )
    
    @staticmethod
    def rate_limit_exceeded(retry_after: int = 60) -> Dict[str, Any]:
        """Rate limit exceeded"""
        return ErrorResponse.create_error_response(
            ErrorCode.RATE_LIMIT_EXCEEDED,
            "You're sending messages too quickly. Please slow down.",
            ErrorSeverity.LOW,
            retry_after=retry_after,
            user_action="Wait a moment before sending another message"
        )
    
    @staticmethod
    def ai_service_error() -> Dict[str, Any]:
        """AI service is experiencing issues"""
        return ErrorResponse.create_error_response(
            ErrorCode.AI_SERVICE_ERROR,
            "I'm experiencing some technical difficulties. Please try again in a moment.",
            ErrorSeverity.MEDIUM,
            retry_after=30,
            user_action="Try rephrasing your message or contact support"
        )
    
    @staticmethod
    def ai_service_overloaded() -> Dict[str, Any]:
        """AI service is overloaded"""
        return ErrorResponse.create_error_response(
            ErrorCode.AI_OVERLOADED,
            "I'm currently handling many requests. Please wait a moment and try again.",
            ErrorSeverity.MEDIUM,
            retry_after=60,
            user_action="Please wait a minute and try again"
        )
    
    @staticmethod
    def laravel_api_unavailable() -> Dict[str, Any]:
        """Laravel API is unavailable"""
        return ErrorResponse.create_error_response(
            ErrorCode.LARAVEL_UNAVAILABLE,
            "I'm having trouble accessing product information right now. Some features may be limited.",
            ErrorSeverity.MEDIUM,
            user_action="I can still help with general questions, but product searches may not work"
        )
    
    @staticmethod
    def invalid_message_format() -> Dict[str, Any]:
        """Invalid message format"""
        return ErrorResponse.create_error_response(
            ErrorCode.INVALID_FORMAT,
            "I didn't understand the format of your message. Please try again.",
            ErrorSeverity.LOW,
            user_action="Please send a regular text message"
        )
    
    @staticmethod
    def empty_message() -> Dict[str, Any]:
        """Empty message not allowed"""
        return ErrorResponse.create_error_response(
            ErrorCode.EMPTY_MESSAGE,
            "Please type a message to get started!",
            ErrorSeverity.LOW,
            user_action="Type your question or request in the chat box"
        )
    
    @staticmethod
    def message_too_long(max_length: int = 1000) -> Dict[str, Any]:
        """Message is too long"""
        return ErrorResponse.create_error_response(
            ErrorCode.MESSAGE_TOO_LONG,
            f"Your message is too long. Please keep it under {max_length} characters.",
            ErrorSeverity.LOW,
            details={"max_length": max_length},
            user_action="Please shorten your message and try again"
        )
    
    @staticmethod
    def service_unavailable() -> Dict[str, Any]:
        """Service is temporarily unavailable"""
        return ErrorResponse.create_error_response(
            ErrorCode.SERVICE_UNAVAILABLE,
            "The AI assistant is temporarily unavailable. Please try again later.",
            ErrorSeverity.CRITICAL,
            retry_after=300,
            user_action="Please contact customer support if this continues"
        )
    
    @staticmethod
    def internal_error() -> Dict[str, Any]:
        """Internal server error"""
        return ErrorResponse.create_error_response(
            ErrorCode.INTERNAL_ERROR,
            "Something went wrong on our end. We're working to fix it.",
            ErrorSeverity.HIGH,
            retry_after=120,
            user_action="Please try again in a few minutes or contact support"
        )

# Convenience functions for common scenarios
def create_auth_error() -> Dict[str, Any]:
    return ErrorResponse.authentication_required()

def create_rate_limit_error(retry_after: int = 60) -> Dict[str, Any]:
    return ErrorResponse.rate_limit_exceeded(retry_after)

def create_ai_error() -> Dict[str, Any]:
    return ErrorResponse.ai_service_error()

def create_validation_error(message: str) -> Dict[str, Any]:
    return ErrorResponse.create_error_response(
        ErrorCode.INVALID_FORMAT,
        message,
        ErrorSeverity.LOW
    )