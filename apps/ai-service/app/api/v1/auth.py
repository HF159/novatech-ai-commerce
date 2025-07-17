"""
Authentication API Endpoints

JWT token verification and user authentication endpoints.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.core.auth import get_current_user, get_current_user_optional, TokenData, auth_service
from app.models.user import UserProfile, UserProfileUpdate
from app.database.mongodb import get_user_profile, create_user_profile, update_user_profile

router = APIRouter()

class TokenVerifyRequest(BaseModel):
    """Token verification request"""
    token: str

class TokenVerifyResponse(BaseModel):
    """Token verification response"""
    valid: bool
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    expires_at: Optional[str] = None

class UserProfileResponse(BaseModel):
    """User profile response"""
    profile: UserProfile
    laravel_data: Optional[dict] = None

@router.post("/verify", response_model=TokenVerifyResponse)
async def verify_token(request: TokenVerifyRequest):
    """
    Verify JWT token
    
    Args:
        request: Token verification request
        
    Returns:
        TokenVerifyResponse: Token validation result
    """
    try:
        token_data = await auth_service.authenticate_user(
            token=request.token,
            verify_with_laravel=True
        )
        
        return TokenVerifyResponse(
            valid=True,
            user_id=token_data.user_id,
            email=token_data.email,
            role=token_data.role.value,
            expires_at=token_data.exp.isoformat()
        )
        
    except Exception as e:
        return TokenVerifyResponse(
            valid=False
        )

@router.get("/user", response_model=UserProfileResponse)
async def get_current_user_profile(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get current authenticated user's profile
    
    Args:
        current_user: Authenticated user from token
        
    Returns:
        UserProfileResponse: User profile data
    """
    try:
        # Get AI service user profile
        ai_profile = await get_user_profile(current_user.user_id)
        
        # If no AI profile exists, create one
        if not ai_profile:
            ai_profile = UserProfile(
                universal_id=current_user.user_id,
                email=current_user.email,
                role=current_user.role,
                laravel_user_id=current_user.laravel_user_id
            )
            
            await create_user_profile(ai_profile)
        
        # Optionally get Laravel user data
        laravel_data = None
        try:
            from app.services.laravel_integration import laravel_client
            laravel_data = await laravel_client.get_user_profile(current_user.user_id)
        except Exception as e:
            # Laravel data is optional
            pass
        
        return UserProfileResponse(
            profile=ai_profile,
            laravel_data=laravel_data
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user profile: {str(e)}"
        )

@router.put("/profile", response_model=UserProfile)
async def update_user_profile_endpoint(
    profile_update: UserProfileUpdate,
    current_user: TokenData = Depends(get_current_user)
):
    """
    Update user profile
    
    Args:
        profile_update: Profile update data
        current_user: Authenticated user
        
    Returns:
        UserProfile: Updated user profile
    """
    try:
        # Update AI service profile
        update_data = profile_update.dict(exclude_unset=True)
        
        success = await update_user_profile(current_user.user_id, update_data)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail="User profile not found"
            )
        
        # Get updated profile
        updated_profile = await get_user_profile(current_user.user_id)
        
        if not updated_profile:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve updated profile"
            )
        
        return updated_profile
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update user profile: {str(e)}"
        )

@router.get("/status")
async def get_auth_status(
    current_user: Optional[TokenData] = Depends(get_current_user_optional)
):
    """
    Get authentication status
    
    Args:
        current_user: Optional authenticated user
        
    Returns:
        Dict: Authentication status
    """
    if current_user:
        return {
            "authenticated": True,
            "user_id": current_user.user_id,
            "email": current_user.email,
            "role": current_user.role.value,
            "laravel_user_id": current_user.laravel_user_id
        }
    else:
        return {
            "authenticated": False
        }

@router.post("/refresh")
async def refresh_token(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Refresh JWT token (if needed for AI service)
    
    Args:
        current_user: Authenticated user
        
    Returns:
        Dict: New token information
    """
    try:
        # Create new service token for internal use
        new_token = await auth_service.create_service_token(
            user_id=current_user.user_id,
            role=current_user.role
        )
        
        return {
            "token": new_token,
            "user_id": current_user.user_id,
            "expires_in": 86400  # 24 hours in seconds
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to refresh token: {str(e)}"
        )

@router.get("/permissions")
async def get_user_permissions(
    current_user: TokenData = Depends(get_current_user)
):
    """
    Get user permissions and role information
    
    Args:
        current_user: Authenticated user
        
    Returns:
        Dict: User permissions and capabilities
    """
    try:
        permissions = {
            "role": current_user.role.value,
            "can_access_admin": current_user.role.value in ["admin", "owner"],
            "can_access_business_ai": current_user.role.value in ["admin", "owner"],
            "can_view_analytics": current_user.role.value in ["admin", "owner", "support"],
            "can_chat": True,  # All authenticated users can chat
            "can_get_recommendations": True,  # All authenticated users can get recommendations
            "rate_limits": {
                "chat_messages_per_minute": 60,
                "ai_requests_per_minute": 10,
                "voice_queries_per_minute": 5
            }
        }
        
        return permissions
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get user permissions: {str(e)}"
        )

@router.get("/health")
async def auth_health_check():
    """
    Authentication service health check
    
    Returns:
        Dict: Health status
    """
    try:
        # Test Laravel connection
        from app.services.laravel_integration import laravel_client
        laravel_connected = await laravel_client.verify_connection()
        
        return {
            "status": "healthy",
            "services": {
                "auth_service": "operational",
                "laravel_connection": "connected" if laravel_connected else "disconnected"
            },
            "timestamp": "2023-01-01T00:00:00Z"
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": "2023-01-01T00:00:00Z"
        }