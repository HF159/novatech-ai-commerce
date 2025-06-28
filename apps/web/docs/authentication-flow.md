# Authentication Flow Documentation

## Authentication Architecture

### Overview

The application implements JWT-based authentication with refresh tokens, role-based access control (RBAC), and permission-based authorization. The frontend manages authentication state through Redux and provides seamless user experience with automatic token refresh.

## Backend Authentication Requirements

### Authentication Endpoints

#### POST /auth/login
```json
// Request
{
  "email": "user@example.com",
  "password": "password123"
}

// Success Response (200)
{
  "user": {
    "id": "user_123",
    "email": "user@example.com",
    "firstName": "John",
    "lastName": "Doe",
    "role": "customer", // "customer", "manager", "admin"
    "permissions": [
      "product:read",
      "cart:write",
      "order:read",
      "profile:write"
    ],
    "avatar": "https://example.com/avatars/user_123.jpg",
    "isEmailVerified": true,
    "createdAt": "2024-01-01T00:00:00.000Z",
    "updatedAt": "2024-01-01T00:00:00.000Z"
  },
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refreshToken": "refresh_token_string",
  "expiresIn": 3600 // seconds
}

// Error Response (401)
{
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid email or password",
    "timestamp": "2024-01-01T00:00:00.000Z"
  }
}
```

#### POST /auth/register
```json
// Request
{
  "email": "newuser@example.com",
  "password": "password123",
  "firstName": "Jane",
  "lastName": "Smith",
  "phone": "+1234567890", // optional
  "dateOfBirth": "1990-01-01" // optional
}

// Success Response (201)
// Same structure as login response

// Error Response (409) - Email exists
{
  "error": {
    "code": "EMAIL_ALREADY_EXISTS",
    "message": "An account with this email already exists",
    "field": "email"
  }
}

// Error Response (422) - Validation error
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "validationErrors": [
      {
        "field": "password",
        "code": "TOO_WEAK",
        "message": "Password must contain at least 8 characters with uppercase, lowercase, and numbers"
      }
    ]
  }
}
```

#### POST /auth/refresh
```json
// Request
{
  "refreshToken": "refresh_token_string"
}

// Success Response (200)
{
  "token": "new_jwt_token",
  "refreshToken": "new_refresh_token", // optional: rotate refresh tokens
  "expiresIn": 3600
}

// Error Response (401)
{
  "error": {
    "code": "INVALID_REFRESH_TOKEN",
    "message": "Refresh token is invalid or expired"
  }
}
```

#### GET /auth/me
```json
// Request Headers
{
  "Authorization": "Bearer jwt_token"
}

// Success Response (200)
{
  "user": {
    // Same user object structure as login
  }
}

// Error Response (401)
{
  "error": {
    "code": "TOKEN_EXPIRED",
    "message": "Access token has expired"
  }
}
```

#### POST /auth/logout
```json
// Request Headers
{
  "Authorization": "Bearer jwt_token"
}

// Request Body
{
  "refreshToken": "refresh_token_string" // optional, for token blacklisting
}

// Success Response (200)
{
  "message": "Logged out successfully"
}
```

### Password Reset Flow

#### POST /auth/forgot-password
```json
// Request
{
  "email": "user@example.com"
}

// Success Response (200)
{
  "message": "Password reset instructions sent to your email"
}

// Note: Always return success to prevent email enumeration
```

#### POST /auth/reset-password
```json
// Request
{
  "token": "reset_token_from_email",
  "newPassword": "newpassword123"
}

// Success Response (200)
{
  "message": "Password reset successfully"
}

// Error Response (400)
{
  "error": {
    "code": "INVALID_RESET_TOKEN",
    "message": "Reset token is invalid or expired"
  }
}
```

### Email Verification

#### POST /auth/verify-email
```json
// Request
{
  "token": "verification_token_from_email"
}

// Success Response (200)
{
  "message": "Email verified successfully",
  "user": {
    // Updated user object with isEmailVerified: true
  }
}
```

#### POST /auth/resend-verification
```json
// Request Headers
{
  "Authorization": "Bearer jwt_token"
}

// Success Response (200)
{
  "message": "Verification email sent"
}
```

## Role and Permission System

### Role Definitions

```typescript
interface Role {
  name: string;
  permissions: string[];
}

const roles: Record<string, Role> = {
  customer: {
    name: 'Customer',
    permissions: [
      'product:read',
      'cart:read',
      'cart:write',
      'wishlist:read',
      'wishlist:write',
      'order:read',
      'order:write',
      'profile:read',
      'profile:write',
      'review:read',
      'review:write'
    ]
  },
  manager: {
    name: 'Manager',
    permissions: [
      // All customer permissions plus:
      'product:write',
      'order:manage',
      'customer:read',
      'analytics:read',
      'inventory:read',
      'inventory:write'
    ]
  },
  admin: {
    name: 'Administrator',
    permissions: [
      // All manager permissions plus:
      'user:read',
      'user:write',
      'user:delete',
      'role:manage',
      'system:configure',
      'audit:read'
    ]
  }
};
```

### Permission Format

Permissions follow the format: `resource:action`

**Resources:**
- `product` - Product catalog
- `cart` - Shopping cart
- `wishlist` - User wishlist
- `order` - Order management
- `user` - User management
- `customer` - Customer data
- `analytics` - Business analytics
- `inventory` - Stock management
- `review` - Product reviews
- `profile` - User profile
- `role` - Role management
- `system` - System configuration
- `audit` - Audit logs

**Actions:**
- `read` - View/list resources
- `write` - Create/update resources
- `delete` - Remove resources
- `manage` - Full CRUD operations

## Frontend Authentication Implementation

### Redux Auth State

```typescript
// src/store/slices/authSlice.ts
interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  loading: boolean;
  error: string | null;
  loginAttempts: number;
  lastLoginAttempt: number | null;
}

const initialState: AuthState = {
  isAuthenticated: false,
  user: null,
  token: localStorage.getItem('token'),
  refreshToken: localStorage.getItem('refreshToken'),
  loading: false,
  error: null,
  loginAttempts: 0,
  lastLoginAttempt: null
};
```

### Authentication Actions

```typescript
// Login action
export const login = createAsyncThunk(
  'auth/login',
  async (credentials: LoginCredentials, { rejectWithValue }) => {
    try {
      const response = await authService.login(credentials);
      
      // Store tokens
      localStorage.setItem('token', response.data.token);
      localStorage.setItem('refreshToken', response.data.refreshToken);
      
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data?.error || {
        code: 'LOGIN_FAILED',
        message: 'Login failed'
      });
    }
  }
);

// Auto-login on app start
export const initializeAuth = createAsyncThunk(
  'auth/initialize',
  async (_, { rejectWithValue }) => {
    const token = localStorage.getItem('token');
    if (!token) {
      return rejectWithValue('No token found');
    }

    try {
      const response = await authService.getCurrentUser();
      return {
        user: response.data.user,
        token
      };
    } catch (error: any) {
      // Clear invalid tokens
      localStorage.removeItem('token');
      localStorage.removeItem('refreshToken');
      return rejectWithValue('Token validation failed');
    }
  }
);

// Logout action
export const logout = createAsyncThunk(
  'auth/logout',
  async (_, { getState }) => {
    const state = getState() as RootState;
    const refreshToken = state.auth.refreshToken;
    
    try {
      if (refreshToken) {
        await authService.logout(refreshToken);
      }
    } catch (error) {
      // Continue with logout even if API call fails
      console.warn('Logout API call failed:', error);
    } finally {
      // Always clear local storage
      localStorage.removeItem('token');
      localStorage.removeItem('refreshToken');
    }
  }
);
```

### Token Management

```typescript
// src/services/tokenManager.ts
class TokenManager {
  private refreshPromise: Promise<string> | null = null;

  async getValidToken(): Promise<string | null> {
    const token = localStorage.getItem('token');
    if (!token) return null;

    // Check if token is expired
    if (this.isTokenExpired(token)) {
      return this.refreshToken();
    }

    return token;
  }

  private isTokenExpired(token: string): boolean {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const now = Date.now() / 1000;
      return payload.exp < now;
    } catch {
      return true;
    }
  }

  private async refreshToken(): Promise<string | null> {
    // Prevent multiple refresh attempts
    if (this.refreshPromise) {
      return this.refreshPromise;
    }

    this.refreshPromise = this.performRefresh();
    
    try {
      return await this.refreshPromise;
    } finally {
      this.refreshPromise = null;
    }
  }

  private async performRefresh(): Promise<string | null> {
    const refreshToken = localStorage.getItem('refreshToken');
    if (!refreshToken) {
      this.clearAuth();
      return null;
    }

    try {
      const response = await axios.post('/auth/refresh', { refreshToken });
      const { token, refreshToken: newRefreshToken } = response.data;

      localStorage.setItem('token', token);
      if (newRefreshToken) {
        localStorage.setItem('refreshToken', newRefreshToken);
      }

      return token;
    } catch (error) {
      this.clearAuth();
      return null;
    }
  }

  private clearAuth() {
    localStorage.removeItem('token');
    localStorage.removeItem('refreshToken');
    store.dispatch(logout());
  }
}

export const tokenManager = new TokenManager();
```

### Protected Routes

```typescript
// src/components/shared/ProtectedRoute.tsx
interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRole?: string;
  requiredPermissions?: string[];
  fallback?: React.ReactNode;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredRole,
  requiredPermissions,
  fallback = <Navigate to="/login" />
}) => {
  const { isAuthenticated, user, loading } = useAppSelector(state => state.auth);
  const location = useLocation();

  // Show loading while checking authentication
  if (loading) {
    return <LoadingSpinner />;
  }

  // Redirect to login if not authenticated
  if (!isAuthenticated || !user) {
    return <Navigate to="/login" state={{ from: location.pathname }} />;
  }

  // Check role requirement
  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/unauthorized" />;
  }

  // Check permission requirements
  if (requiredPermissions && !hasPermissions(user.permissions, requiredPermissions)) {
    return <Navigate to="/unauthorized" />;
  }

  return <>{children}</>;
};

// Permission utility
const hasPermissions = (userPermissions: string[], requiredPermissions: string[]): boolean => {
  return requiredPermissions.every(permission => 
    userPermissions.includes(permission)
  );
};
```

### Permission-Based Component Rendering

```typescript
// src/hooks/usePermissions.ts
export const usePermissions = () => {
  const { user } = useAppSelector(state => state.auth);

  const hasPermission = useCallback((permission: string): boolean => {
    return user?.permissions?.includes(permission) || false;
  }, [user?.permissions]);

  const hasRole = useCallback((role: string): boolean => {
    return user?.role === role;
  }, [user?.role]);

  const hasAnyPermission = useCallback((permissions: string[]): boolean => {
    return permissions.some(permission => hasPermission(permission));
  }, [hasPermission]);

  const hasAllPermissions = useCallback((permissions: string[]): boolean => {
    return permissions.every(permission => hasPermission(permission));
  }, [hasPermission]);

  return {
    hasPermission,
    hasRole,
    hasAnyPermission,
    hasAllPermissions,
    isAdmin: hasRole('admin'),
    isManager: hasRole('manager'),
    isCustomer: hasRole('customer')
  };
};

// Usage in components
const ProductActions = () => {
  const { hasPermission } = usePermissions();

  return (
    <div className="product-actions">
      {hasPermission('product:read') && <ViewButton />}
      {hasPermission('product:write') && <EditButton />}
      {hasPermission('product:delete') && <DeleteButton />}
    </div>
  );
};
```

### Session Management

```typescript
// src/hooks/useSession.ts
export const useSession = () => {
  const dispatch = useAppDispatch();
  const { isAuthenticated, user } = useAppSelector(state => state.auth);

  // Session timeout warning
  useEffect(() => {
    let timeoutId: NodeJS.Timeout;
    let warningId: NodeJS.Timeout;

    const resetTimer = () => {
      clearTimeout(timeoutId);
      clearTimeout(warningId);

      // Show warning 5 minutes before session expires
      warningId = setTimeout(() => {
        dispatch(showSessionWarning());
      }, 25 * 60 * 1000); // 25 minutes

      // Auto-logout after 30 minutes of inactivity
      timeoutId = setTimeout(() => {
        dispatch(logout());
        dispatch(showAlert({
          type: 'info',
          message: 'Your session has expired. Please log in again.'
        }));
      }, 30 * 60 * 1000); // 30 minutes
    };

    if (isAuthenticated) {
      // Reset timer on user activity
      const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart'];
      const resetTimerHandler = () => resetTimer();

      events.forEach(event => {
        document.addEventListener(event, resetTimerHandler, true);
      });

      resetTimer();

      return () => {
        clearTimeout(timeoutId);
        clearTimeout(warningId);
        events.forEach(event => {
          document.removeEventListener(event, resetTimerHandler, true);
        });
      };
    }
  }, [isAuthenticated, dispatch]);

  const extendSession = useCallback(async () => {
    try {
      await tokenManager.refreshToken();
      dispatch(hideSessionWarning());
    } catch (error) {
      dispatch(logout());
    }
  }, [dispatch]);

  return {
    extendSession
  };
};
```

### Login Form Implementation

```typescript
// src/components/auth/Login.tsx
const Login = () => {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    rememberMe: false
  });
  
  const { loading, error, loginAttempts } = useAppSelector(state => state.auth);
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const location = useLocation();
  
  const from = location.state?.from || '/';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      await dispatch(login(formData)).unwrap();
      navigate(from, { replace: true });
    } catch (error) {
      // Error is handled by Redux reducer
    }
  };

  // Account lockout after 5 failed attempts
  const isAccountLocked = loginAttempts >= 5;

  return (
    <form onSubmit={handleSubmit} className="login-form">
      <Input
        type="email"
        name="email"
        value={formData.email}
        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
        placeholder="Email"
        required
        disabled={isAccountLocked}
      />
      
      <Input
        type="password"
        name="password"
        value={formData.password}
        onChange={(e) => setFormData({ ...formData, password: e.target.value })}
        placeholder="Password"
        required
        disabled={isAccountLocked}
      />
      
      <label>
        <input
          type="checkbox"
          checked={formData.rememberMe}
          onChange={(e) => setFormData({ ...formData, rememberMe: e.target.checked })}
          disabled={isAccountLocked}
        />
        Remember me
      </label>
      
      {error && <ErrorMessage error={error} />}
      
      {isAccountLocked && (
        <AlertMessage type="error">
          Account temporarily locked due to multiple failed login attempts.
          Please try again later.
        </AlertMessage>
      )}
      
      <Button 
        type="submit" 
        loading={loading} 
        disabled={isAccountLocked}
      >
        Login
      </Button>
      
      <div className="login-links">
        <Link to="/forgot-password">Forgot Password?</Link>
        <Link to="/register">Create Account</Link>
      </div>
    </form>
  );
};
```

## Security Requirements

### Token Security

1. **JWT Access Token:**
   - Short expiration time (15-30 minutes)
   - Include user ID, role, and essential permissions
   - Use strong signing algorithm (RS256 recommended)

2. **Refresh Token:**
   - Longer expiration (7-30 days)
   - Stored securely on backend
   - Rotate on use (optional but recommended)
   - Revocable for logout/security events

3. **Storage Security:**
   - Tokens in localStorage (acceptable for this use case)
   - Never store in cookies without proper security flags
   - Clear tokens on logout and browser close

### Rate Limiting

Backend should implement rate limiting for authentication endpoints:

```json
// Rate limiting requirements
{
  "/auth/login": "5 requests per 15 minutes per IP",
  "/auth/register": "3 requests per hour per IP",
  "/auth/forgot-password": "3 requests per hour per email",
  "/auth/refresh": "20 requests per hour per user"
}
```

### Security Headers

Backend should return appropriate security headers:

```http
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

This authentication flow provides a secure, user-friendly authentication system with proper token management, role-based access control, and comprehensive error handling.