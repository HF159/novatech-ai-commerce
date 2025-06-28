# Technical Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Application                     │
├─────────────────┬─────────────────┬─────────────────────────┤
│   Presentation  │   Application   │       Infrastructure     │
│     Layer       │     Layer       │         Layer           │
├─────────────────┼─────────────────┼─────────────────────────┤
│ • React Components │ • Redux Store   │ • API Client (Axios)   │
│ • Route Components │ • Async Thunks │ • WebSocket Client      │
│ • UI Components    │ • Selectors     │ • Local Storage        │
│ • Layout Components│ • Middleware    │ • Session Storage      │
└─────────────────┴─────────────────┴─────────────────────────┘
                            │
                            │ HTTP/WebSocket
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend API Server                       │
├─────────────────────────────────────────────────────────────┤
│ • REST API Endpoints                                        │
│ • Authentication Service                                    │
│ • Business Logic                                           │
│ • Database Layer                                           │
│ • File Storage                                             │
│ • WebSocket Server                                         │
└─────────────────────────────────────────────────────────────┘
```

## Application Layers

### Presentation Layer

**Components Structure**:
```
src/components/
├── pages/              # Route-level components
│   ├── Home.tsx
│   ├── ProductList.tsx
│   └── ProductDetail.tsx
├── features/           # Feature-specific components
│   ├── auth/
│   ├── cart/
│   ├── products/
│   └── admin/
├── shared/             # Reusable UI components
│   ├── Button.tsx
│   ├── Card.tsx
│   ├── Modal.tsx
│   └── LoadingSpinner.tsx
└── layout/             # Layout components
    ├── Header.tsx
    ├── Footer.tsx
    └── AdminLayout.tsx
```

**Component Hierarchy**:
```
App
├── Router
├── Provider (Redux)
├── ErrorBoundary
└── Layout Components
    ├── Header
    │   ├── Navigation
    │   ├── SearchBar
    │   ├── CartIcon
    │   └── UserMenu
    ├── Main Content
    │   └── Route Components
    │       ├── ProductList
    │       │   ├── FilterSidebar
    │       │   ├── ProductGrid
    │       │   └── Pagination
    │       └── ProductDetail
    │           ├── ImageGallery
    │           ├── ProductInfo
    │           ├── AddToCart
    │           └── Reviews
    └── Footer
```

### Application Layer (State Management)

**Redux Store Architecture**:
```typescript
RootState = {
  auth: {
    user: User | null,
    token: string | null,
    isAuthenticated: boolean,
    permissions: string[],
    loading: boolean,
    error: string | null
  },
  products: {
    byId: Record<string, Product>,
    allIds: string[],
    featured: string[],
    searchResults: string[],
    filters: ProductFilters,
    pagination: PaginationData,
    loading: boolean,
    error: string | null
  },
  cart: {
    items: CartItem[],
    totals: CartTotals,
    loading: boolean,
    error: string | null,
    lastUpdated: timestamp
  },
  wishlist: {
    items: string[], // Product IDs
    loading: boolean,
    error: string | null
  },
  ui: {
    theme: 'light' | 'dark',
    isMobileMenuOpen: boolean,
    modals: ModalState[],
    alerts: Alert[],
    loading: boolean
  }
}
```

**Data Flow Pattern**:
```
User Interaction → Component Event Handler → Redux Action → 
API Service → Backend → Response → Redux Reducer → 
Component Re-render → UI Update
```

### Infrastructure Layer

**API Client Configuration**:
```typescript
// Centralized API client with interceptors
const api = axios.create({
  baseURL: process.env.VITE_API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor for authentication
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for error handling and token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    // Handle 401 errors and token refresh
    if (error.response?.status === 401) {
      // Attempt token refresh
      // Redirect to login if refresh fails
    }
    return Promise.reject(error);
  }
);
```

## Design Patterns

### Container-Presenter Pattern

**Container Components** (Smart Components):
- Manage state and side effects
- Handle data fetching and business logic
- Connect to Redux store
- Pass data to presenter components

```typescript
// Container Component
const ProductListContainer: React.FC = () => {
  const dispatch = useAppDispatch();
  const { products, loading, error, filters } = useAppSelector(state => state.products);
  
  useEffect(() => {
    dispatch(fetchProducts(filters));
  }, [filters, dispatch]);
  
  const handleFilterChange = (newFilters: ProductFilters) => {
    dispatch(updateFilters(newFilters));
  };
  
  return (
    <ProductListPresenter
      products={products}
      loading={loading}
      error={error}
      filters={filters}
      onFilterChange={handleFilterChange}
    />
  );
};
```

**Presenter Components** (Dumb Components):
- Focus on UI rendering
- Receive data via props
- Handle UI events and call callbacks
- No direct state management or side effects

```typescript
// Presenter Component
interface ProductListPresenterProps {
  products: Product[];
  loading: boolean;
  error: string | null;
  filters: ProductFilters;
  onFilterChange: (filters: ProductFilters) => void;
}

const ProductListPresenter: React.FC<ProductListPresenterProps> = ({
  products,
  loading,
  error,
  filters,
  onFilterChange
}) => {
  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;
  
  return (
    <div className="product-list">
      <FilterSidebar filters={filters} onChange={onFilterChange} />
      <ProductGrid products={products} />
    </div>
  );
};
```

### Service Layer Pattern

All API interactions go through service modules:

```typescript
// src/services/productService.ts
export const productService = {
  getProducts: (filters: ProductFilters): Promise<ProductListResponse> =>
    api.get('/products', { params: filters }).then(res => res.data),
    
  getProduct: (id: string): Promise<Product> =>
    api.get(`/products/${id}`).then(res => res.data),
    
  searchProducts: (query: string): Promise<Product[]> =>
    api.get('/products/search', { params: { q: query } }).then(res => res.data),
    
  createProduct: (productData: CreateProductRequest): Promise<Product> =>
    api.post('/admin/products', productData).then(res => res.data),
};
```

### Custom Hooks Pattern

Encapsulate reusable logic in custom hooks:

```typescript
// src/hooks/useProduct.ts
export const useProduct = (productId: string) => {
  const dispatch = useAppDispatch();
  const product = useAppSelector(state => selectProductById(state, productId));
  const loading = useAppSelector(state => state.products.loading);
  const error = useAppSelector(state => state.products.error);
  
  useEffect(() => {
    if (!product) {
      dispatch(fetchProduct(productId));
    }
  }, [productId, product, dispatch]);
  
  return { product, loading, error };
};

// src/hooks/useCart.ts
export const useCart = () => {
  const dispatch = useAppDispatch();
  const cart = useAppSelector(state => state.cart);
  
  const addToCart = useCallback((productId: string, quantity: number) => {
    dispatch(addCartItem({ productId, quantity }));
  }, [dispatch]);
  
  const removeFromCart = useCallback((itemId: string) => {
    dispatch(removeCartItem(itemId));
  }, [dispatch]);
  
  const updateQuantity = useCallback((itemId: string, quantity: number) => {
    dispatch(updateCartItemQuantity({ itemId, quantity }));
  }, [dispatch]);
  
  return {
    ...cart,
    addToCart,
    removeFromCart,
    updateQuantity
  };
};
```

## Security Architecture

### Authentication Flow

```
1. User Login Request
   ↓
2. Backend Validates Credentials
   ↓
3. Backend Returns JWT + Refresh Token
   ↓
4. Frontend Stores Tokens (localStorage)
   ↓
5. API Requests Include JWT in Authorization Header
   ↓
6. Backend Validates JWT on Each Request
   ↓
7. On JWT Expiry (401), Frontend Attempts Refresh
   ↓
8. If Refresh Succeeds, Retry Original Request
   ↓
9. If Refresh Fails, Redirect to Login
```

### Authorization Patterns

**Role-Based Access Control (RBAC)**:
```typescript
// Route protection
<ProtectedRoute requiredRole="admin">
  <AdminDashboard />
</ProtectedRoute>

// Component-level authorization
const ProductActions = () => {
  const { user } = useAppSelector(state => state.auth);
  
  return (
    <div>
      {hasPermission(user, 'product:read') && <ViewButton />}
      {hasPermission(user, 'product:write') && <EditButton />}
      {hasPermission(user, 'product:delete') && <DeleteButton />}
    </div>
  );
};

// Permission utility
const hasPermission = (user: User | null, permission: string): boolean => {
  return user?.permissions?.includes(permission) || false;
};
```

### Data Protection

**Sensitive Data Handling**:
- No sensitive data in localStorage (only tokens)
- API keys and secrets in environment variables
- Client-side input validation and sanitization
- XSS prevention through React's built-in escaping

## Performance Architecture

### Code Splitting Strategy

```typescript
// Route-level splitting
const ProductList = lazy(() => import('./components/products/ProductList'));
const AdminDashboard = lazy(() => import('./components/admin/AdminDashboard'));

// Feature-level splitting
const ChartComponent = lazy(() => import('./components/charts/ChartComponent'));

// Third-party library splitting
const loadDatePicker = () => import('react-datepicker');
```

### State Optimization

**Normalized State Structure**:
```typescript
// Instead of nested arrays
const products = [
  { id: '1', name: 'Product 1', category: { id: 'cat1', name: 'Electronics' } },
  { id: '2', name: 'Product 2', category: { id: 'cat1', name: 'Electronics' } }
];

// Use normalized structure
const state = {
  products: {
    byId: {
      '1': { id: '1', name: 'Product 1', categoryId: 'cat1' },
      '2': { id: '2', name: 'Product 2', categoryId: 'cat1' }
    },
    allIds: ['1', '2']
  },
  categories: {
    byId: {
      'cat1': { id: 'cat1', name: 'Electronics' }
    },
    allIds: ['cat1']
  }
};
```

**Memoization Strategy**:
```typescript
// Expensive selectors
const selectFilteredProducts = createSelector(
  [selectAllProducts, selectFilters],
  (products, filters) => {
    // Expensive filtering/sorting logic
    return products.filter(/* ... */).sort(/* ... */);
  }
);

// Component memoization
const ProductCard = React.memo(({ product }) => {
  // Component rendering
});

// Hook memoization
const useExpensiveCalculation = (data) => {
  return useMemo(() => {
    return data.reduce(/* expensive calculation */, initialValue);
  }, [data]);
};
```

### Caching Strategy

**API Response Caching**:
```typescript
// Redux RTK Query for advanced caching
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

export const apiSlice = createApi({
  reducerPath: 'api',
  baseQuery: fetchBaseQuery({
    baseUrl: '/api',
    prepareHeaders: (headers, { getState }) => {
      const token = (getState() as RootState).auth.token;
      if (token) {
        headers.set('authorization', `Bearer ${token}`);
      }
      return headers;
    },
  }),
  tagTypes: ['Product', 'Order', 'User'],
  endpoints: (builder) => ({
    getProducts: builder.query<Product[], ProductFilters>({
      query: (filters) => ({ url: '/products', params: filters }),
      providesTags: ['Product'],
      // Cache for 5 minutes
      keepUnusedDataFor: 300,
    }),
  }),
});
```

**Browser Caching**:
- Static assets with cache headers
- Service worker for offline capability
- IndexedDB for large data sets

## Real-time Architecture

### WebSocket Integration

```typescript
// WebSocket connection management
class WebSocketManager {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  
  connect(token: string) {
    this.ws = new WebSocket(`${WS_URL}?token=${token}`);
    
    this.ws.onopen = () => {
      console.log('WebSocket connected');
      this.reconnectAttempts = 0;
    };
    
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };
    
    this.ws.onclose = () => {
      this.handleReconnect();
    };
    
    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  }
  
  private handleMessage(message: WebSocketMessage) {
    switch (message.type) {
      case 'STOCK_UPDATE':
        store.dispatch(updateProductStock(message.data));
        break;
      case 'ORDER_STATUS':
        store.dispatch(updateOrderStatus(message.data));
        break;
      case 'CART_SYNC':
        store.dispatch(syncCart(message.data));
        break;
    }
  }
  
  private handleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      setTimeout(() => {
        this.reconnectAttempts++;
        this.connect(getCurrentToken());
      }, 1000 * Math.pow(2, this.reconnectAttempts)); // Exponential backoff
    }
  }
}
```

## Testing Architecture

### Testing Strategy

**Unit Tests**:
- Redux reducers and actions
- Utility functions and helpers
- Custom hooks
- API service functions

**Integration Tests**:
- Component + Redux integration
- API service integration
- Route navigation flows

**E2E Tests**:
- Critical user journeys
- Authentication flows
- Purchase workflows

```typescript
// Example test structure
describe('ProductList Component', () => {
  describe('Unit Tests', () => {
    it('renders product cards correctly', () => {
      // Component rendering test
    });
    
    it('handles filter changes', () => {
      // Event handling test
    });
  });
  
  describe('Integration Tests', () => {
    it('fetches products on mount', () => {
      // Redux integration test
    });
    
    it('updates URL on filter change', () => {
      // Router integration test
    });
  });
});
```

## Deployment Architecture

### Build Configuration

```typescript
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  build: {
    target: 'es2015',
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          redux: ['@reduxjs/toolkit', 'react-redux'],
          router: ['react-router-dom'],
          ui: ['@headlessui/react', '@heroicons/react']
        }
      }
    }
  },
  define: {
    __APP_VERSION__: JSON.stringify(process.env.npm_package_version),
    __BUILD_DATE__: JSON.stringify(new Date().toISOString())
  }
});
```

### Environment Configuration

```typescript
// Environment-specific configurations
interface AppConfig {
  apiBaseUrl: string;
  wsUrl: string;
  enableDevTools: boolean;
  logLevel: 'debug' | 'info' | 'warn' | 'error';
  features: {
    enablePWA: boolean;
    enableAnalytics: boolean;
    enableHotjar: boolean;
  };
}

const config: AppConfig = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:3000/api',
  wsUrl: import.meta.env.VITE_WS_URL || 'ws://localhost:3000/ws',
  enableDevTools: import.meta.env.DEV,
  logLevel: (import.meta.env.VITE_LOG_LEVEL as any) || 'info',
  features: {
    enablePWA: import.meta.env.VITE_ENABLE_PWA === 'true',
    enableAnalytics: import.meta.env.VITE_ENABLE_ANALYTICS === 'true',
    enableHotjar: import.meta.env.VITE_ENABLE_HOTJAR === 'true'
  }
};
```

## Monitoring and Observability

### Error Tracking

```typescript
// Error boundary with error reporting
class ErrorBoundary extends Component {
  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    // Log to error tracking service
    errorTrackingService.logError(error, {
      componentStack: errorInfo.componentStack,
      user: getCurrentUser(),
      route: window.location.pathname,
      timestamp: new Date().toISOString()
    });
  }
}
```

### Performance Monitoring

```typescript
// Performance metrics collection
const performanceMonitor = {
  trackPageLoad: (pageName: string) => {
    const loadTime = performance.now();
    analytics.track('Page Load', {
      page: pageName,
      loadTime,
      userAgent: navigator.userAgent
    });
  },
  
  trackApiCall: (endpoint: string, duration: number, success: boolean) => {
    analytics.track('API Call', {
      endpoint,
      duration,
      success,
      timestamp: Date.now()
    });
  }
};
```

This architecture provides a scalable, maintainable foundation for the e-commerce frontend while ensuring proper separation of concerns, performance optimization, and seamless backend integration.