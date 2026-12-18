"""
Comprehensive Error Handling System

Custom exception classes, error handlers, and error response formatting
for the AI ecommerce FastAPI service.
"""

import logging
import traceback
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum

from fastapi import FastAPI, Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, ResponseValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import ValidationError

logger = logging.getLogger(__name__)

class ErrorCode(Enum):
    """Standardized error codes for the application"""
    
    # Authentication & Authorization
    INVALID_CREDENTIALS = "AUTH001"
    TOKEN_EXPIRED = "AUTH002"
    INSUFFICIENT_PERMISSIONS = "AUTH003"
    INVALID_TOKEN = "AUTH004"
    
    # User Management
    USER_NOT_FOUND = "USER001"
    USER_ALREADY_EXISTS = "USER002"
    INVALID_USER_DATA = "USER003"
    
    # AI Service
    AI_SERVICE_UNAVAILABLE = "AI001"
    OPENAI_API_ERROR = "AI002"
    INVALID_AI_REQUEST = "AI003"
    AI_QUOTA_EXCEEDED = "AI004"
    
    # Database
    DATABASE_CONNECTION_ERROR = "DB001"
    DATABASE_OPERATION_FAILED = "DB002"
    MONGODB_ERROR = "DB003"
    NEO4J_ERROR = "DB004"
    REDIS_ERROR = "DB005"
    
    # Laravel Integration
    LARAVEL_API_ERROR = "LARAVEL001"
    LARAVEL_CONNECTION_FAILED = "LARAVEL002"
    LARAVEL_AUTHENTICATION_FAILED = "LARAVEL003"
    
    # Business Intelligence
    INSUFFICIENT_DATA = "BI001"
    ANALYSIS_FAILED = "BI002"
    FORECAST_ERROR = "BI003"
    
    # Voice Assistant
    AUDIO_PROCESSING_ERROR = "VOICE001"
    TRANSCRIPTION_FAILED = "VOICE002"
    SPEECH_SYNTHESIS_FAILED = "VOICE003"
    UNSUPPORTED_AUDIO_FORMAT = "VOICE004"
    
    # File Operations
    FILE_NOT_FOUND = "FILE001"
    FILE_TOO_LARGE = "FILE002"
    INVALID_FILE_FORMAT = "FILE003"
    FILE_UPLOAD_FAILED = "FILE004"
    
    # Rate Limiting
    RATE_LIMIT_EXCEEDED = "RATE001"
    
    # Validation
    VALIDATION_ERROR = "VAL001"
    INVALID_INPUT = "VAL002"
    MISSING_REQUIRED_FIELD = "VAL003"
    
    # General
    INTERNAL_SERVER_ERROR = "GEN001"
    SERVICE_UNAVAILABLE = "GEN002"
    TIMEOUT_ERROR = "GEN003"
    CONFIGURATION_ERROR = "GEN004"

class BaseAPIException(Exception):
    """Base exception class for API errors"""
    
    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
        user_message: Optional[str] = None
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        self.user_message = user_message or message
        self.timestamp = datetime.now()
        super().__init__(message)

class AuthenticationError(BaseAPIException):
    """Authentication related errors"""
    
    def __init__(
        self,
        message: str = "Authentication failed",
        error_code: ErrorCode = ErrorCode.INVALID_CREDENTIALS,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=details,
            user_message="Please check your credentials and try again"
        )

class AuthorizationError(BaseAPIException):
    """Authorization related errors"""
    
    def __init__(
        self,
        message: str = "Insufficient permissions",
        error_code: ErrorCode = ErrorCode.INSUFFICIENT_PERMISSIONS,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_403_FORBIDDEN,
            details=details,
            user_message="You don't have permission to access this resource"
        )

class UserNotFoundError(BaseAPIException):
    """User not found error"""
    
    def __init__(
        self,
        user_id: str,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=f"User with ID '{user_id}' not found",
            error_code=ErrorCode.USER_NOT_FOUND,
            status_code=status.HTTP_404_NOT_FOUND,
            details=details or {"user_id": user_id},
            user_message="User not found"
        )

class AIServiceError(BaseAPIException):
    """AI service related errors"""
    
    def __init__(
        self,
        message: str = "AI service error",
        error_code: ErrorCode = ErrorCode.AI_SERVICE_UNAVAILABLE,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
            user_message="AI service is temporarily unavailable. Please try again later."
        )

class DatabaseError(BaseAPIException):
    """Database related errors"""
    
    def __init__(
        self,
        message: str = "Database operation failed",
        error_code: ErrorCode = ErrorCode.DATABASE_OPERATION_FAILED,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
            user_message="A database error occurred. Please try again later."
        )

class LaravelIntegrationError(BaseAPIException):
    """Laravel integration errors"""
    
    def __init__(
        self,
        message: str = "Laravel API error",
        error_code: ErrorCode = ErrorCode.LARAVEL_API_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details,
            user_message="External service error. Please try again later."
        )

class BusinessIntelligenceError(BaseAPIException):
    """Business intelligence errors"""
    
    def __init__(
        self,
        message: str = "Business analysis failed",
        error_code: ErrorCode = ErrorCode.ANALYSIS_FAILED,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
            user_message="Unable to complete business analysis. Please check your data and try again."
        )

class VoiceAssistantError(BaseAPIException):
    """Voice assistant errors"""
    
    def __init__(
        self,
        message: str = "Voice processing failed",
        error_code: ErrorCode = ErrorCode.AUDIO_PROCESSING_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
            user_message="Unable to process audio. Please check your audio file and try again."
        )

class FileOperationError(BaseAPIException):
    """File operation errors"""
    
    def __init__(
        self,
        message: str = "File operation failed",
        error_code: ErrorCode = ErrorCode.FILE_UPLOAD_FAILED,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
            user_message="File operation failed. Please check your file and try again."
        )

class RateLimitError(BaseAPIException):
    """Rate limiting errors"""
    
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        retry_after: int = 60,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=ErrorCode.RATE_LIMIT_EXCEEDED,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            details=details or {"retry_after": retry_after},
            user_message=f"Too many requests. Please wait {retry_after} seconds before trying again."
        )

class ValidationError(BaseAPIException):
    """Validation errors"""
    
    def __init__(
        self,
        message: str = "Validation failed",
        field_errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code=ErrorCode.VALIDATION_ERROR,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details or {"field_errors": field_errors or []},
            user_message="Please check your input and try again."
        )

def format_error_response(
    error: BaseAPIException,
    request_id: Optional[str] = None,
    include_traceback: bool = False
) -> Dict[str, Any]:
    """Format error response in a standardized way"""
    
    response = {
        "error": {
            "code": error.error_code.value,
            "message": error.user_message,
            "timestamp": error.timestamp.isoformat(),
            "details": error.details
        }
    }
    
    if request_id:
        response["request_id"] = request_id
    
    # Include technical details in debug mode
    if include_traceback:
        response["error"]["technical_message"] = error.message
        response["error"]["traceback"] = traceback.format_exc()
    
    return response

async def base_api_exception_handler(request: Request, exc: BaseAPIException) -> JSONResponse:
    """Handler for custom API exceptions"""
    
    request_id = getattr(request.state, "request_id", None)
    include_traceback = getattr(request.app.state, "debug", False)
    
    # Log the error
    logger.error(
        f"[{request_id}] {exc.error_code.value}: {exc.message}",
        extra={
            "request_id": request_id,
            "error_code": exc.error_code.value,
            "status_code": exc.status_code,
            "path": request.url.path,
            "method": request.method,
            "details": exc.details
        },
        exc_info=True
    )
    
    response_data = format_error_response(
        exc, 
        request_id, 
        include_traceback
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=response_data
    )

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handler for FastAPI HTTP exceptions"""
    
    request_id = getattr(request.state, "request_id", None)
    
    # Convert to our standardized format
    error_response = {
        "error": {
            "code": "HTTP_ERROR",
            "message": exc.detail if isinstance(exc.detail, str) else "HTTP error occurred",
            "timestamp": datetime.now().isoformat(),
            "details": {"status_code": exc.status_code}
        }
    }
    
    if request_id:
        error_response["request_id"] = request_id
    
    # Log HTTP errors
    logger.warning(
        f"[{request_id}] HTTP {exc.status_code}: {exc.detail}",
        extra={
            "request_id": request_id,
            "status_code": exc.status_code,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handler for Pydantic validation errors"""
    
    request_id = getattr(request.state, "request_id", None)
    
    # Extract field errors
    field_errors = []
    for error in exc.errors():
        field_errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
            "input": error.get("input")
        })
    
    validation_error = ValidationError(
        message="Request validation failed",
        field_errors=field_errors
    )
    
    return await base_api_exception_handler(request, validation_error)

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handler for unexpected exceptions"""
    
    request_id = getattr(request.state, "request_id", None)
    include_traceback = getattr(request.app.state, "debug", False)
    
    # Log the unexpected error
    logger.error(
        f"[{request_id}] Unexpected error: {str(exc)}",
        extra={
            "request_id": request_id,
            "error_type": type(exc).__name__,
            "path": request.url.path,
            "method": request.method
        },
        exc_info=True
    )
    
    # Create a generic internal server error
    internal_error = BaseAPIException(
        message=str(exc),
        error_code=ErrorCode.INTERNAL_SERVER_ERROR,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        user_message="An unexpected error occurred. Please try again later."
    )
    
    response_data = format_error_response(
        internal_error,
        request_id,
        include_traceback
    )
    
    return JSONResponse(
        status_code=500,
        content=response_data
    )

def setup_error_handlers(app: FastAPI) -> FastAPI:
    """Configure error handlers for the FastAPI application"""
    
    # Custom API exceptions
    app.add_exception_handler(BaseAPIException, base_api_exception_handler)
    
    # FastAPI HTTP exceptions
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    
    # Validation errors
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ResponseValidationError, validation_exception_handler)
    
    # Catch-all for unexpected exceptions
    app.add_exception_handler(Exception, general_exception_handler)
    
    return app

# Utility functions for raising common errors

def raise_user_not_found(user_id: str) -> None:
    """Raise user not found error"""
    raise UserNotFoundError(user_id)

def raise_authentication_error(message: str = "Invalid credentials") -> None:
    """Raise authentication error"""
    raise AuthenticationError(message)

def raise_authorization_error(message: str = "Insufficient permissions") -> None:
    """Raise authorization error"""
    raise AuthorizationError(message)

def raise_ai_service_error(message: str = "AI service unavailable") -> None:
    """Raise AI service error"""
    raise AIServiceError(message)

def raise_database_error(message: str = "Database operation failed") -> None:
    """Raise database error"""
    raise DatabaseError(message)

def raise_validation_error(message: str, field_errors: Optional[List[Dict]] = None) -> None:
    """Raise validation error"""
    raise ValidationError(message, field_errors)

def raise_file_error(message: str, error_code: ErrorCode = ErrorCode.FILE_UPLOAD_FAILED) -> None:
    """Raise file operation error"""
    raise FileOperationError(message, error_code)

def raise_voice_error(message: str, error_code: ErrorCode = ErrorCode.AUDIO_PROCESSING_ERROR) -> None:
    """Raise voice assistant error"""
    raise VoiceAssistantError(message, error_code)

def raise_business_intelligence_error(message: str) -> None:
    """Raise business intelligence error"""
    raise BusinessIntelligenceError(message)