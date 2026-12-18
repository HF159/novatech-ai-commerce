"""
API Dependencies

Common dependencies for FastAPI endpoints including authentication,
database connections, and service verification.
"""

from fastapi import HTTPException, Depends, Header
from typing import Optional
import logging

from app.config.settings_simple import settings

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.auth import TokenData


logger = logging.getLogger(__name__)

async def verify_service_token(
    x_service_token: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None)
) -> bool:
    """
    Verify service-to-service authentication token
    
    Used for Laravel -> FastAPI webhook authentication
    """
    # Check X-Service-Token header first
    if x_service_token:
        if x_service_token == getattr(settings, 'SERVICE_API_KEY', None):
            return True
    
    # Check Authorization header
    if authorization:
        if authorization.startswith("Bearer "):
            token = authorization[7:]  # Remove "Bearer " prefix
            if token == getattr(settings, 'SERVICE_API_KEY', None):
                return True
    
    # If no valid token found
    raise HTTPException(
        status_code=401,
        detail="Invalid or missing service token"
    )

async def get_current_user_id(
    authorization: Optional[str] = Header(None)
) -> Optional[str]:
    """
    Extract user ID from Laravel Sanctum token
    
    This validates Sanctum tokens by calling Laravel API
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    try:
        from app.core.auth import auth_service, AuthenticationError
        
        token = authorization[7:]  # Remove "Bearer " prefix
        
        # For Sanctum tokens, we MUST verify with Laravel since tokens can't be decoded locally
        token_data = await auth_service.authenticate_user(token, verify_with_laravel=True)
        
        return token_data.user_id
        
    except AuthenticationError as e:
        logger.warning(f"Sanctum token authentication failed: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Failed to validate Sanctum token: {str(e)}")
        return None

async def get_current_user(
    authorization: Optional[str] = Header(None)
) -> Optional["TokenData"]:
    """
    Get current authenticated user from Laravel Sanctum token
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    try:
        from app.core.auth import auth_service, AuthenticationError
        
        token = authorization[7:]  # Remove "Bearer " prefix
        
        # Sanctum tokens must be verified with Laravel API
        token_data = await auth_service.authenticate_user(token, verify_with_laravel=True)
        
        return token_data
        
    except Exception as e:
        logger.warning(f"Sanctum authentication failed: {str(e)}")
        return None

async def get_current_user_optional(
    authorization: Optional[str] = Header(None)
) -> Optional["TokenData"]:
    """
    Get current user optionally (same as get_current_user but with clear naming)
    """
    return await get_current_user(authorization)

async def require_authentication(
    user_id: Optional[str] = Depends(get_current_user_id)
) -> str:
    """
    Require user authentication for protected endpoints
    """
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )
    return user_id

async def require_user(
    user: Optional["TokenData"] = Depends(get_current_user)
) -> "TokenData":
    """
    Require authenticated user (returns full user data)
    """
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )
    return user

async def require_admin(
    user: Optional["TokenData"] = Depends(get_current_user)
) -> "TokenData":
    """
    Require admin user authentication
    """
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )
    
    from app.models.user import UserRole
    if user.role not in [UserRole.ADMIN, UserRole.OWNER]:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    
    return user

async def get_admin_user(
    user: "TokenData" = Depends(require_admin)
) -> "TokenData":
    """
    Get admin user (alias for require_admin)
    """
    return user

async def get_admin_user_from_token(token: str) -> "TokenData":
    """
    Get admin user from token string (for WebSocket authentication)
    """
    try:
        from app.core.auth import auth_service, AuthenticationError
        
        # Sanctum tokens must be verified with Laravel API
        token_data = await auth_service.authenticate_user(token, verify_with_laravel=True)
        
        from app.models.user import UserRole
        if token_data.role not in [UserRole.ADMIN, UserRole.OWNER]:
            raise HTTPException(
                status_code=403,
                detail="Admin access required"
            )
        
        return token_data
        
    except AuthenticationError as e:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed"
        )
    except Exception as e:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

async def require_business_user(
    user: Optional["TokenData"] = Depends(get_current_user)
) -> "TokenData":
    """
    Require business user authentication (admin, owner, support)
    """
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )
    
    from app.models.user import UserRole
    if user.role not in [UserRole.ADMIN, UserRole.OWNER, UserRole.SUPPORT]:
        raise HTTPException(
            status_code=403,
            detail="Business access required"
        )
    
    return user

async def get_mongodb():
    """
    Get MongoDB database connection
    """
    try:
        from app.config.database import get_mongodb
        return await get_mongodb()
    except Exception as e:
        logger.error(f"Failed to get MongoDB connection: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

async def get_neo4j():
    """
    Get Neo4j database connection
    """
    try:
        from app.config.database import get_neo4j
        return await get_neo4j()
    except Exception as e:
        logger.error(f"Failed to get Neo4j connection: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="Graph database connection failed"
        )