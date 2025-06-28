# Error Handling Specifications

## Error Handling Strategy

### Frontend Error Categories

1. **Network Errors** - API connectivity issues
2. **Authentication Errors** - Token/session problems
3. **Authorization Errors** - Permission/role issues
4. **Validation Errors** - Form/input validation
5. **Application Errors** - JavaScript runtime errors
6. **Business Logic Errors** - Backend business rules

## Backend Error Response Contract

### Standardized Error Format

All backend endpoints must return errors in this format:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": "Additional context or help text",
    "field": "fieldName",
    "timestamp": "2024-01-01T00:00:00.000Z",
    "path": "/api/endpoint",
    "traceId": "uuid-trace-id"
  }
}
```

### Required Error Codes

| Code | HTTP Status | Description | Frontend Action |
|------|-------------|-------------|-----------------|
| `INVALID_CREDENTIALS` | 401 | Login failed | Show login error, clear form |
| `TOKEN_EXPIRED` | 401 | Access token expired | Attempt token refresh |
| `TOKEN_INVALID` | 401 | Malformed token | Clear auth, redirect to login |
| `INSUFFICIENT_PERMISSIONS` | 403 | User lacks permissions | Show unauthorized message |
| `RESOURCE_NOT_FOUND` | 404 | Resource doesn't exist | Show 404 page or message |
| `VALIDATION_ERROR` | 422 | Request validation failed | Show field-specific errors |
| `DUPLICATE_RESOURCE` | 409 | Resource already exists | Show conflict message |
| `STOCK_INSUFFICIENT` | 409 | Not enough inventory | Update cart, show stock error |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests | Show rate limit message, retry |
| `PAYMENT_FAILED` | 402 | Payment processing error | Show payment error, retry option |
| `INTERNAL_ERROR` | 500 | Server error | Show generic error, report issue |

### Field Validation Errors

For form validation, include field-specific errors:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": "Please check the highlighted fields",
    "validationErrors": [
      {
        "field": "email",
        "code": "INVALID_FORMAT",
        "message": "Please enter a valid email address"
      },
      {
        "field": "password",
        "code": "TOO_SHORT",
        "message": "Password must be at least 8 characters"
      }
    ]
  }
}
```

## Frontend Error Handling Implementation

### Global Error Handler

```typescript
// src/utils/errorHandler.ts
export interface AppError {
  code: string;
  message: string;
  details?: string;
  field?: string;
  timestamp: string;
  path?: string;
}

export const handleApiError = (error: any): AppError => {
  // Network error
  if (!error.response) {
    return {
      code: 'NETWORK_ERROR',
      message: 'Unable to connect to the server. Please check your internet connection.',
      timestamp: new Date().toISOString()
    };
  }

  // Extract standardized error from response
  const apiError = error.response.data?.error;
  if (apiError) {
    return {
      code: apiError.code,
      message: apiError.message,
      details: apiError.details,
      field: apiError.field,
      timestamp: apiError.timestamp || new Date().toISOString(),
      path: apiError.path
    };
  }

  // Fallback for non-standard errors
  return {
    code: 'UNKNOWN_ERROR',
    message: 'An unexpected error occurred. Please try again.',
    timestamp: new Date().toISOString()
  };
};
```

### Component-Level Error Handling

```typescript
// Component error state management
interface ComponentErrorState {
  error: AppError | null;
  loading: boolean;
  retryCount: number;
}

const useErrorHandler = () => {
  const dispatch = useAppDispatch();

  return useCallback((error: any, context?: string) => {
    const appError = handleApiError(error);
    
    // Log error for debugging
    console.error('Error in component:', context, appError);
    
    // Handle specific error types
    switch (appError.code) {
      case 'TOKEN_EXPIRED':
      case 'TOKEN_INVALID':
        dispatch(logout());
        break;
      
      case 'INSUFFICIENT_PERMISSIONS':
        dispatch(showAlert({
          type: 'error',
          message: 'You don\'t have permission to perform this action.',
          duration: 5000
        }));
        break;
      
      case 'NETWORK_ERROR':
        dispatch(showAlert({
          type: 'error',
          message: 'Connection lost. Please check your internet connection.',
          action: { text: 'Retry', callback: () => window.location.reload() }
        }));
        break;
      
      default:
        dispatch(showAlert({
          type: 'error',
          message: appError.message,
          duration: 4000
        }));
    }
    
    return appError;
  }, [dispatch]);
};
```

### Form Validation Error Handling

```typescript
// Form error state management
interface FormErrors {
  [field: string]: string;
}

const useFormErrors = () => {
  const [errors, setErrors] = useState<FormErrors>({});

  const setFieldError = (field: string, message: string) => {
    setErrors(prev => ({ ...prev, [field]: message }));
  };

  const clearFieldError = (field: string) => {
    setErrors(prev => {
      const { [field]: removed, ...rest } = prev;
      return rest;
    });
  };

  const setValidationErrors = (validationErrors: ValidationError[]) => {
    const newErrors: FormErrors = {};
    validationErrors.forEach(error => {
      newErrors[error.field] = error.message;
    });
    setErrors(newErrors);
  };

  const clearAllErrors = () => setErrors({});

  return {
    errors,
    hasErrors: Object.keys(errors).length > 0,
    setFieldError,
    clearFieldError,
    setValidationErrors,
    clearAllErrors
  };
};

// Example usage in form component
const LoginForm = () => {
  const { errors, setValidationErrors, clearAllErrors } = useFormErrors();
  const handleError = useErrorHandler();

  const handleSubmit = async (formData: LoginData) => {
    clearAllErrors();
    
    try {
      await authService.login(formData);
    } catch (error) {
      const appError = handleError(error, 'LoginForm');
      
      // Handle validation errors specifically
      if (appError.code === 'VALIDATION_ERROR' && error.response?.data?.error?.validationErrors) {
        setValidationErrors(error.response.data.error.validationErrors);
      }
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <Input
        name="email"
        error={errors.email}
        onChange={() => clearFieldError('email')}
      />
      <Input
        name="password"
        type="password"
        error={errors.password}
        onChange={() => clearFieldError('password')}
      />
    </form>
  );
};
```

### API Service Error Handling

```typescript
// src/services/api.ts error interceptor
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Handle token expiration
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      const errorCode = error.response.data?.error?.code;
      
      if (errorCode === 'TOKEN_EXPIRED') {
        try {
          const refreshToken = localStorage.getItem('refreshToken');
          if (refreshToken) {
            const response = await axios.post('/auth/refresh', { refreshToken });
            const { token } = response.data;
            
            localStorage.setItem('token', token);
            originalRequest.headers.Authorization = `Bearer ${token}`;
            
            return api(originalRequest);
          }
        } catch (refreshError) {
          // Refresh failed, clear auth state
          localStorage.removeItem('token');
          localStorage.removeItem('refreshToken');
          store.dispatch(logout());
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      } else if (errorCode === 'TOKEN_INVALID') {
        // Invalid token, immediately logout
        localStorage.removeItem('token');
        localStorage.removeItem('refreshToken');
        store.dispatch(logout());
        window.location.href = '/login';
      }
    }

    // Handle rate limiting
    if (error.response?.status === 429) {
      const retryAfter = error.response.headers['retry-after'];
      if (retryAfter) {
        // Show rate limit message with retry time
        store.dispatch(showAlert({
          type: 'warning',
          message: `Too many requests. Please wait ${retryAfter} seconds.`,
          duration: parseInt(retryAfter) * 1000
        }));
      }
    }

    return Promise.reject(error);
  }
);
```

### Error Boundary Implementation

```typescript
// src/components/shared/ErrorBoundary.tsx
interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: ErrorInfo | null;
}

class ErrorBoundary extends Component<
  { children: React.ReactNode; fallback?: React.ComponentType<{ error: Error }> },
  ErrorBoundaryState
> {
  constructor(props: any) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    this.setState({ errorInfo });
    
    // Log error to error reporting service
    this.logErrorToService(error, errorInfo);
  }

  logErrorToService(error: Error, errorInfo: ErrorInfo) {
    const errorData = {
      message: error.message,
      stack: error.stack,
      componentStack: errorInfo.componentStack,
      url: window.location.href,
      userAgent: navigator.userAgent,
      timestamp: new Date().toISOString(),
      userId: store.getState().auth.user?.id
    };

    // Send to error tracking service
    fetch('/api/errors/client', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(errorData)
    }).catch(console.error);
  }

  render() {
    if (this.state.hasError) {
      const FallbackComponent = this.props.fallback || DefaultErrorFallback;
      return <FallbackComponent error={this.state.error!} />;
    }

    return this.props.children;
  }
}

const DefaultErrorFallback = ({ error }: { error: Error }) => (
  <div className="error-boundary">
    <h2>Something went wrong</h2>
    <p>{error.message}</p>
    <button onClick={() => window.location.reload()}>
      Reload Page
    </button>
  </div>
);
```

## User Experience Error Patterns

### Loading and Error States

```typescript
// Consistent loading/error state component
interface AsyncStateProps {
  loading: boolean;
  error: AppError | null;
  children: React.ReactNode;
  onRetry?: () => void;
  emptyState?: React.ReactNode;
  isEmpty?: boolean;
}

const AsyncState: React.FC<AsyncStateProps> = ({
  loading,
  error,
  children,
  onRetry,
  emptyState,
  isEmpty
}) => {
  if (loading) {
    return <LoadingSpinner />;
  }

  if (error) {
    return (
      <ErrorMessage
        error={error}
        onRetry={onRetry}
        showRetry={error.code === 'NETWORK_ERROR'}
      />
    );
  }

  if (isEmpty && emptyState) {
    return <>{emptyState}</>;
  }

  return <>{children}</>;
};
```

### Toast Notifications for Errors

```typescript
// Alert/Toast system for error notifications
interface Alert {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  message: string;
  details?: string;
  duration?: number;
  action?: {
    text: string;
    callback: () => void;
  };
}

const useAlerts = () => {
  const dispatch = useAppDispatch();

  const showError = (error: AppError) => {
    dispatch(addAlert({
      id: generateId(),
      type: 'error',
      message: error.message,
      details: error.details,
      duration: 5000
    }));
  };

  const showSuccess = (message: string) => {
    dispatch(addAlert({
      id: generateId(),
      type: 'success',
      message,
      duration: 3000
    }));
  };

  return { showError, showSuccess };
};
```

### Retry Mechanisms

```typescript
// Retry hook for failed requests
const useRetry = <T>(
  asyncFunction: () => Promise<T>,
  maxRetries: number = 3,
  retryDelay: number = 1000
) => {
  const [retryCount, setRetryCount] = useState(0);
  const [isRetrying, setIsRetrying] = useState(false);

  const retry = useCallback(async (): Promise<T> => {
    if (retryCount >= maxRetries) {
      throw new Error('Max retry attempts reached');
    }

    setIsRetrying(true);
    setRetryCount(prev => prev + 1);

    try {
      // Exponential backoff
      const delay = retryDelay * Math.pow(2, retryCount);
      await new Promise(resolve => setTimeout(resolve, delay));
      
      const result = await asyncFunction();
      setRetryCount(0); // Reset on success
      return result;
    } finally {
      setIsRetrying(false);
    }
  }, [asyncFunction, retryCount, maxRetries, retryDelay]);

  return {
    retry,
    retryCount,
    isRetrying,
    canRetry: retryCount < maxRetries
  };
};
```

## Error Prevention Strategies

### Input Validation

```typescript
// Client-side validation before API calls
const validateProductForm = (data: ProductFormData): ValidationError[] => {
  const errors: ValidationError[] = [];

  if (!data.name || data.name.length < 3) {
    errors.push({
      field: 'name',
      code: 'TOO_SHORT',
      message: 'Product name must be at least 3 characters'
    });
  }

  if (!data.price || data.price <= 0) {
    errors.push({
      field: 'price',
      code: 'INVALID_VALUE',
      message: 'Price must be greater than 0'
    });
  }

  if (!data.category) {
    errors.push({
      field: 'category',
      code: 'REQUIRED',
      message: 'Category is required'
    });
  }

  return errors;
};

// Usage in form submission
const handleSubmit = async (formData: ProductFormData) => {
  const validationErrors = validateProductForm(formData);
  
  if (validationErrors.length > 0) {
    setValidationErrors(validationErrors);
    return;
  }

  try {
    await productService.createProduct(formData);
    showSuccess('Product created successfully');
  } catch (error) {
    handleError(error, 'ProductForm');
  }
};
```

### Optimistic Updates with Rollback

```typescript
// Optimistic update pattern for better UX
const useOptimisticUpdate = <T>(
  updateFunction: (data: T) => Promise<T>,
  rollbackFunction: (data: T) => void
) => {
  const [isOptimistic, setIsOptimistic] = useState(false);

  const performOptimisticUpdate = async (
    optimisticData: T,
    serverUpdate: () => Promise<T>
  ) => {
    setIsOptimistic(true);
    
    // Apply optimistic update immediately
    updateFunction(optimisticData);

    try {
      // Perform server update
      const serverData = await serverUpdate();
      
      // Confirm with server data
      updateFunction(serverData);
    } catch (error) {
      // Rollback optimistic update
      rollbackFunction(optimisticData);
      throw error;
    } finally {
      setIsOptimistic(false);
    }
  };

  return { performOptimisticUpdate, isOptimistic };
};
```

## Error Monitoring and Analytics

### Error Tracking Requirements

```typescript
// Error data collection for backend analysis
interface ErrorReport {
  errorCode: string;
  message: string;
  stack?: string;
  url: string;
  userAgent: string;
  timestamp: string;
  userId?: string;
  sessionId: string;
  component?: string;
  action?: string;
  additionalContext?: Record<string, any>;
}

const reportError = (error: AppError, context?: any) => {
  const errorReport: ErrorReport = {
    errorCode: error.code,
    message: error.message,
    url: window.location.href,
    userAgent: navigator.userAgent,
    timestamp: error.timestamp,
    userId: getCurrentUser()?.id,
    sessionId: getSessionId(),
    additionalContext: context
  };

  // Send to analytics/monitoring service
  analytics.track('Error Occurred', errorReport);
};
```

This error handling specification ensures consistent, user-friendly error management across the application while providing the backend team with clear requirements for error response formats and handling patterns.