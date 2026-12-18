"""
Authentication System

JWT authentication sharing with Laravel and WebSocket authentication.
Handles token validation, user authentication, and role-based access control.
"""

from jose import jwt
from jose.exceptions import JWTError
import httpx
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from app.config.settings_simple import settings
from app.models.user import UserProfile, UserRole

logger = logging.getLogger(__name__)

# Security scheme for Bearer token
security = HTTPBearer()

class TokenData(BaseModel):
    """Token data extracted from JWT"""
    user_id: str
    email: str
    role: UserRole
    laravel_user_id: Optional[int] = None
    exp: datetime
    iat: datetime

class AuthenticationError(Exception):
    """Custom authentication error"""
    pass

class AuthorizationError(Exception):
    """Custom authorization error"""
    pass

class AuthService:
    """
    Authentication service for JWT token validation and user management
    """
    
    def __init__(self):
        self.jwt_secret = settings.JWT_SECRET_KEY
        self.jwt_algorithm = settings.JWT_ALGORITHM
        self.laravel_base_url = settings.LARAVEL_BASE_URL
        self.service_token = settings.LARAVEL_SERVICE_TOKEN
        self.http_client = httpx.AsyncClient(timeout=settings.LARAVEL_TIMEOUT)
    
    async def validate_jwt_token(self, token: str) -> TokenData:
        """
        Validate JWT token and extract user data
        
        Args:
            token: JWT token string
            
        Returns:
            TokenData: Extracted token data
            
        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            # Decode JWT token
            payload = jwt.decode(
                token, 
                self.jwt_secret, 
                algorithms=[self.jwt_algorithm]
            )
            
            # Extract required fields
            user_id = payload.get("sub")
            email = payload.get("email")
            role = payload.get("role", "customer")
            laravel_user_id = payload.get("laravel_user_id")
            exp = datetime.fromtimestamp(payload.get("exp", 0))
            iat = datetime.fromtimestamp(payload.get("iat", 0))
            
            if not user_id or not email:
                raise AuthenticationError("Invalid token payload")
            
            # Check if token is expired
            if exp < datetime.now():
                raise AuthenticationError("Token has expired")
            
            return TokenData(
                user_id=user_id,
                email=email,
                role=UserRole(role),
                laravel_user_id=laravel_user_id,
                exp=exp,
                iat=iat
            )
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except JWTError as e:
            raise AuthenticationError(f"Invalid token: {str(e)}")
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise AuthenticationError("Token validation failed")
    
    async def validate_sanctum_token(self, token: str) -> TokenData:
        """
        Validate Laravel Sanctum token by calling Laravel API
        
        Args:
            token: Laravel Sanctum token string (format: id|token)
            
        Returns:
            TokenData: Extracted token data from Laravel API
            
        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            logger.info(f"Validating Sanctum token: {token[:20]}...")
            
            # Call Laravel API to validate token and get user data
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            
            response = await self.http_client.get(
                f"{self.laravel_base_url}/api/auth/user",
                headers=headers
            )
            
            if response.status_code == 200:
                response_data = response.json()
                # Handle Laravel API response format: {"user": {...}}
                user_data = response_data.get("user", response_data)
                
                user_id = user_data.get("id") or user_data.get("user_id") or "unknown"
                logger.info(f"Sanctum token validated successfully for user: {user_id}")
                logger.debug(f"Laravel user data received: {user_data}")
                
                # Extract role from Laravel response (role field or roles array)
                role = user_data.get("role", "user")
                if role == "admin":
                    user_role = UserRole.ADMIN
                elif role == "owner":
                    user_role = UserRole.OWNER
                else:
                    user_role = UserRole.CUSTOMER
                
                # Create TokenData from Laravel response
                return TokenData(
                    user_id=str(user_id),
                    email=user_data.get("email", "unknown@example.com"),
                    role=user_role,
                    laravel_user_id=user_id if isinstance(user_id, int) else None,
                    exp=datetime.now() + timedelta(hours=24),  # Assume 24h expiry
                    iat=datetime.now()
                )
            elif response.status_code == 401:
                raise AuthenticationError("Sanctum token is invalid or expired")
            else:
                raise AuthenticationError(f"Laravel API returned status {response.status_code}")
                
        except httpx.RequestError as e:
            logger.error(f"Laravel API connection error: {str(e)}")
            raise AuthenticationError("Cannot verify Sanctum token - Laravel API unreachable")
        except Exception as e:
            logger.error(f"Sanctum token validation error: {str(e)}")
            raise AuthenticationError("Sanctum token validation failed")
    
    async def verify_token_with_laravel(self, token: str) -> Dict[str, Any]:
        """
        Verify token with Laravel API for additional validation
        
        Args:
            token: JWT token string
            
        Returns:
            Dict containing user data from Laravel
            
        Raises:
            AuthenticationError: If Laravel verification fails
        """
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
            
            response = await self.http_client.get(
                f"{self.laravel_base_url}/api/auth/user",
                headers=headers
            )
            
            if response.status_code == 200:
                response_data = response.json()
                # Return the user data from Laravel response
                return response_data.get("user", response_data)
            elif response.status_code == 401:
                raise AuthenticationError("Token not valid in Laravel")
            else:
                raise AuthenticationError(f"Laravel verification failed: {response.status_code}")
                
        except httpx.RequestError as e:
            logger.error(f"Laravel API connection error: {str(e)}")
            raise AuthenticationError("Cannot verify token with Laravel")
        except Exception as e:
            logger.error(f"Laravel verification error: {str(e)}")
            raise AuthenticationError("Laravel verification failed")
    
    def is_jwt_token(self, token: str) -> bool:
        """
        Check if token is a JWT token (has 3 parts separated by dots)
        
        Args:
            token: Token string to check
            
        Returns:
            bool: True if token appears to be JWT, False otherwise
        """
        return token and len(token.split('.')) == 3
    
    def is_sanctum_token(self, token: str) -> bool:
        """
        Check if token is a Laravel Sanctum token (has pipe separator)
        
        Args:
            token: Token string to check
            
        Returns:
            bool: True if token appears to be Sanctum, False otherwise
        """
        return token and '|' in token and len(token.split('|')) == 2
    
    async def authenticate_user(self, token: str, verify_with_laravel: bool = True) -> TokenData:
        """
        Complete user authentication process - prioritizes Laravel Sanctum tokens
        
        Args:
            token: Laravel Sanctum token string (primary) or JWT token (fallback)
            verify_with_laravel: Whether to verify with Laravel API (required for Sanctum)
            
        Returns:
            TokenData: Authenticated user data
            
        Raises:
            AuthenticationError: If authentication fails
        """
        if not token:
            raise AuthenticationError("No token provided")
        
        # Primary: Try Sanctum token validation first (most common for Laravel apps)
        if self.is_sanctum_token(token):
            logger.info("Detected Sanctum token, validating with Laravel API...")
            return await self.validate_sanctum_token(token)
        
        # Secondary: Try direct Laravel API validation (for tokens that don't match Sanctum format)
        if verify_with_laravel:
            try:
                logger.info("Attempting Laravel API token validation...")
                laravel_user = await self.verify_token_with_laravel(token)
                
                # Create TokenData from Laravel response for non-Sanctum tokens
                user_id = laravel_user.get("id", "unknown")
                role = laravel_user.get("role", "user")
                
                if role == "admin":
                    user_role = UserRole.ADMIN
                elif role == "owner":
                    user_role = UserRole.OWNER
                else:
                    user_role = UserRole.CUSTOMER
                
                return TokenData(
                    user_id=str(user_id),
                    email=laravel_user.get("email", "unknown@example.com"),
                    role=user_role,
                    laravel_user_id=user_id if isinstance(user_id, int) else None,
                    exp=datetime.now() + timedelta(hours=24),  # Assume 24h expiry
                    iat=datetime.now()
                )
            except AuthenticationError:
                logger.warning("Laravel API validation failed, trying JWT fallback...")
        
        # Fallback: Try JWT token validation (for backward compatibility or service tokens)
        if self.is_jwt_token(token):
            logger.info("Detected JWT token, validating locally...")
            return await self.validate_jwt_token(token)
        
        # If all methods fail
        raise AuthenticationError("Invalid token - not a valid Sanctum, Laravel API, or JWT token")
    
    async def authenticate_websocket(self, token: str) -> TokenData:
        """
        Authenticate WebSocket connection - prioritizes Laravel Sanctum tokens
        
        Args:
            token: Laravel Sanctum token from WebSocket query parameters
            
        Returns:
            TokenData: Authenticated user data
            
        Raises:
            AuthenticationError: If authentication fails
        """
        # For WebSocket authentication, always verify with Laravel for Sanctum tokens
        # This is the primary authentication method for Laravel applications
        return await self.authenticate_user(token, verify_with_laravel=True)
    
    async def authenticate_websocket_lightweight(self, token: str) -> TokenData:
        """
        Lightweight WebSocket authentication without Laravel API calls
        
        Args:
            token: JWT token from WebSocket query parameters
            
        Returns:
            TokenData: Authenticated user data
            
        Raises:
            AuthenticationError: If authentication fails
        """
        if not token:
            raise AuthenticationError("No token provided")
        
        # For lightweight authentication, only use JWT validation
        if self.is_jwt_token(token):
            return await self.validate_jwt_token(token)
        
        # For non-JWT tokens, create a simple mock authentication for demo purposes
        # In production, you would want to cache Laravel token validation results
        logger.warning(f"Using lightweight authentication for token: {token[:20]}...")
        
        # Extract user info from token if possible, or use defaults
        user_id = "demo_user"  # Default for demo
        
        # Try to extract user info from token format
        if '|' in token:
            # Sanctum token format: id|token
            parts = token.split('|')
            if len(parts) >= 2 and parts[0].isdigit():
                user_id = parts[0]
        
        return TokenData(
            user_id=user_id,
            email=f"user_{user_id}@example.com",
            role=UserRole.CUSTOMER,
            laravel_user_id=int(user_id) if user_id.isdigit() else None,
            exp=datetime.now() + timedelta(hours=24),
            iat=datetime.now()
        )
    
    def check_permission(self, user_role: UserRole, required_roles: List[UserRole]) -> bool:
        """
        Check if user has required permissions
        
        Args:
            user_role: User's current role
            required_roles: List of roles that have access
            
        Returns:
            bool: True if user has permission
        """
        return user_role in required_roles
    
    def require_permission(self, user_role: UserRole, required_roles: List[UserRole]):
        """
        Require specific permissions or raise authorization error
        
        Args:
            user_role: User's current role
            required_roles: List of roles that have access
            
        Raises:
            AuthorizationError: If user doesn't have permission
        """
        if not self.check_permission(user_role, required_roles):
            raise AuthorizationError(f"Access denied. Required roles: {required_roles}")
    
    async def create_service_token(self, user_id: str, role: UserRole) -> str:
        """
        Create internal service token for API communication
        
        Args:
            user_id: User identifier
            role: User role
            
        Returns:
            str: JWT token for service use
        """
        payload = {
            "sub": user_id,
            "role": role.value,
            "iat": datetime.now(),
            "exp": datetime.now() + timedelta(hours=settings.JWT_EXPIRE_HOURS),
            "iss": "ai_ecommerce_service",
            "service": True
        }
        
        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)

# Global auth service instance
auth_service = AuthService()

# Dependency functions for FastAPI

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> TokenData:
    """
    FastAPI dependency to get current authenticated user
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        TokenData: Current user data
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        token_data = await auth_service.authenticate_user(credentials.credentials)
        return token_data
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user_optional(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[TokenData]:
    """
    Optional authentication dependency
    
    Args:
        credentials: Optional HTTP Bearer credentials
        
    Returns:
        Optional[TokenData]: User data if authenticated, None otherwise
    """
    if not credentials:
        return None
    
    try:
        return await auth_service.authenticate_user(credentials.credentials)
    except AuthenticationError:
        return None

def require_role(required_roles: List[UserRole]):
    """
    Dependency factory for role-based access control
    
    Args:
        required_roles: List of roles that have access
        
    Returns:
        Dependency function
    """
    def role_checker(current_user: TokenData = Depends(get_current_user)) -> TokenData:
        try:
            auth_service.require_permission(current_user.role, required_roles)
            return current_user
        except AuthorizationError as e:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(e)
            )
    
    return role_checker

# Common role dependencies
get_admin_user = require_role([UserRole.ADMIN, UserRole.OWNER])
get_owner_user = require_role([UserRole.OWNER])
get_support_user = require_role([UserRole.ADMIN, UserRole.OWNER, UserRole.SUPPORT])

async def authenticate_websocket_user(token: str) -> TokenData:
    """
    Authenticate WebSocket user connection
    
    Args:
        token: JWT token from WebSocket query
        
    Returns:
        TokenData: Authenticated user data
        
    Raises:
        AuthenticationError: If authentication fails
    """
    return await auth_service.authenticate_websocket(token)

class WebSocketAuth:
    """
    WebSocket authentication helper
    """
    
    @staticmethod
    async def authenticate(token: str) -> TokenData:
        """
        Authenticate WebSocket connection
        
        Args:
            token: JWT token from query parameters
            
        Returns:
            TokenData: Authenticated user data
            
        Raises:
            AuthenticationError: If authentication fails
        """
        return await auth_service.authenticate_websocket(token)
    
    @staticmethod
    def extract_token_from_query(query_string: str) -> Optional[str]:
        """
        Extract token from WebSocket query string
        
        Args:
            query_string: WebSocket query string
            
        Returns:
            Optional[str]: Token if found
        """
        try:
            from urllib.parse import parse_qs
            params = parse_qs(query_string)
            tokens = params.get("token", [])
            return tokens[0] if tokens else None
        except Exception:
            return None

# Middleware helper functions

async def verify_api_key(api_key: str) -> bool:
    """
    Verify service API key for internal communication
    
    Args:
        api_key: API key to verify
        
    Returns:
        bool: True if valid
    """
    # In production, this should check against a secure store
    return api_key == settings.LARAVEL_SERVICE_TOKEN

class AuthMiddleware:
    """
    Authentication middleware for additional security
    """
    
    def __init__(self):
        self.auth_service = auth_service
    
    async def __call__(self, request, call_next):
        """
        Process authentication for incoming requests
        """
        # Add authentication context to request
        request.state.auth_service = self.auth_service
        
        # Process request
        response = await call_next(request)
        
        return response

# Rate limiting by user
class UserRateLimiter:
    """
    Rate limiter based on authenticated user
    """
    
    def __init__(self):
        self.user_requests = {}
    
    def is_allowed(self, user_id: str, limit: int = 60, window: int = 60) -> bool:
        """
        Check if user is within rate limit
        
        Args:
            user_id: User identifier
            limit: Request limit per window
            window: Time window in seconds
            
        Returns:
            bool: True if allowed
        """
        now = datetime.now()
        
        if user_id not in self.user_requests:
            self.user_requests[user_id] = []
        
        # Clean old requests
        self.user_requests[user_id] = [
            req_time for req_time in self.user_requests[user_id]
            if (now - req_time).seconds < window
        ]
        
        # Check limit
        if len(self.user_requests[user_id]) >= limit:
            return False
        
        # Add current request
        self.user_requests[user_id].append(now)
        return True

async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    FastAPI dependency to get current user ID
    
    Args:
        credentials: HTTP Bearer credentials
        
    Returns:
        str: Current user ID
        
    Raises:
        HTTPException: If authentication fails
    """
    try:
        token_data = await auth_service.authenticate_user(credentials.credentials)
        return token_data.user_id
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

async def verify_admin_access(user_id: str) -> bool:
    """
    Verify if user has admin/owner access for business AI features
    
    Args:
        user_id: User identifier
        
    Returns:
        bool: True if user has admin access
        
    Raises:
        HTTPException: If user doesn't have admin access
    """
    try:
        # For now, allow all authenticated users for testing
        # In production, this should check user role from Laravel
        # Example: Check if user has admin role in Laravel
        
        # TODO: Implement proper role checking with Laravel API
        # user_data = await laravel_client.get_user_profile(user_token)
        # if user_data.get("role") not in ["admin", "owner"]:
        #     raise HTTPException(status_code=403, detail="Admin access required")
        
        logger.info(f"Admin access granted for user: {user_id}")
        return True
        
    except Exception as e:
        logger.error(f"Admin access verification failed: {str(e)}")
        raise HTTPException(
            status_code=403, 
            detail="Admin access verification failed"
        )

# Global rate limiter instance
user_rate_limiter = UserRateLimiter()