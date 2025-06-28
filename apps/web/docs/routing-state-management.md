# Routing & State Management

## Routing Structure

### Route Configuration

```javascript
// Public Routes
/                     → Home
/products             → ProductList
/products/:id         → ProductDetail
/cart                 → Cart
/wishlist             → Wishlist
/deals                → HotDeals
/login                → Login
/register             → Register
/profile              → UserProfile (protected)

// Admin Routes (protected, role-based)
/admin                → AdminDashboard
/admin/products       → AdminProducts
/admin/orders         → AdminOrders
/admin/customers      → AdminCustomers
/admin/analytics      → AdminAnalytics
/admin/settings       → AdminSettings
/admin/users          → AdminUsers
/admin/reviews        → AdminReviews
/admin/payments       → AdminPayments
/admin/marketing      → AdminMarketing
/admin/profile        → AdminProfile

// Utility Routes
/unauthorized         → Unauthorized
/*                    → 404 Not Found
```

### Route Protection

```typescript
// Protected Route Component
interface ProtectedRouteProps {
  children: React.ReactNode;
  requiredRole?: 'customer' | 'manager' | 'admin';
  requiredPermissions?: string[];
  redirectTo?: string;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({
  children,
  requiredRole,
  requiredPermissions,
  redirectTo = '/login'
}) => {
  const { isAuthenticated, user } = useAppSelector(state => state.auth);
  
  // Authentication check
  if (!isAuthenticated) {
    return <Navigate to={redirectTo} />;
  }
  
  // Role-based authorization
  if (requiredRole && user?.role !== requiredRole) {
    return <Navigate to="/unauthorized" />;
  }
  
  // Permission-based authorization
  if (requiredPermissions && !hasPermissions(user?.permissions, requiredPermissions)) {
    return <Navigate to="/unauthorized" />;
  }
  
  return <>{children}</>;
};
```

### Route Parameters and Query Handling

```javascript
// Product Detail Route
/products/:id
// Backend requirement: GET /products/{id}

// Product List with Filters
/products?category=electronics&minPrice=100&maxPrice=500&page=2
// Backend requirement: GET /products with query parameters

// Search Results
/products?search=laptop&sortBy=price&sortOrder=asc
// Backend requirement: GET /products with search and sort parameters

// Admin Order Management
/admin/orders?status=pending&page=1&limit=50
// Backend requirement: GET /admin/orders with filters
```

### Navigation Guards

```typescript
// Authentication Guard
const useAuthGuard = () => {
  const { isAuthenticated } = useAppSelector(state => state.auth);
  const navigate = useNavigate();
  
  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
    }
  }, [isAuthenticated, navigate]);
};

// Role Guard
const useRoleGuard = (requiredRole: string) => {
  const { user } = useAppSelector(state => state.auth);
  const navigate = useNavigate();
  
  useEffect(() => {
    if (user && user.role !== requiredRole) {
      navigate('/unauthorized');
    }
  }, [user, requiredRole, navigate]);
};
```

## State Management Architecture

### Redux Store Structure

```typescript
interface RootState {
  auth: AuthState;
  products: ProductsState;
  cart: CartState;
  wishlist: WishlistState;
  ui: UIState;
}

// Auth Slice
interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  loading: boolean;
  error: string | null;
  permissions: string[];
}

// Products Slice
interface ProductsState {
  list: Product[];
  current: Product | null;
  featured: Product[];
  filters: ProductFilters;
  pagination: PaginationData;
  loading: boolean;
  error: string | null;
  searchQuery: string;
  searchResults: Product[];
}

// Cart Slice
interface CartState {
  items: CartItem[];
  subtotal: number;
  tax: number;
  shipping: number;
  total: number;
  itemCount: number;
  loading: boolean;
  error: string | null;
  appliedCoupon: Coupon | null;
}

// Wishlist Slice
interface WishlistState {
  items: WishlistItem[];
  totalItems: number;
  loading: boolean;
  error: string | null;
}

// UI Slice
interface UIState {
  loading: boolean;
  isMobileMenuOpen: boolean;
  alerts: Alert[];
  modal: ModalState | null;
  theme: 'light' | 'dark';
  sidebarCollapsed: boolean;
}
```

### State Synchronization with Backend

#### Authentication State
```typescript
// Login Action
const login = createAsyncThunk(
  'auth/login',
  async ({ email, password }: LoginCredentials) => {
    const response = await authService.login(email, password);
    
    // Store tokens in localStorage
    localStorage.setItem('token', response.data.token);
    localStorage.setItem('refreshToken', response.data.refreshToken);
    
    return response.data;
  }
);

// Auto-login on app start
const initializeAuth = createAsyncThunk(
  'auth/initialize',
  async () => {
    const token = localStorage.getItem('token');
    if (token) {
      try {
        const response = await authService.getCurrentUser();
        return { user: response.data, token };
      } catch (error) {
        localStorage.removeItem('token');
        localStorage.removeItem('refreshToken');
        throw error;
      }
    }
    throw new Error('No token found');
  }
);
```

#### Product State Management
```typescript
// Fetch Products with Caching
const fetchProducts = createAsyncThunk(
  'products/fetchProducts',
  async (filters: ProductFilters, { getState }) => {
    const state = getState() as RootState;
    
    // Check if data is already cached and fresh
    if (state.products.list.length > 0 && !filters) {
      return state.products;
    }
    
    const response = await productService.getProducts(filters);
    return response.data;
  }
);

// Real-time Stock Updates
const updateProductStock = createAction<{productId: string, stock: number}>('products/updateStock');

// WebSocket middleware for real-time updates
const websocketMiddleware: Middleware = (store) => (next) => (action) => {
  if (action.type === 'websocket/stockUpdate') {
    store.dispatch(updateProductStock(action.payload));
  }
  return next(action);
};
```

#### Cart State Synchronization
```typescript
// Add to Cart with Optimistic Updates
const addToCart = createAsyncThunk(
  'cart/addItem',
  async ({ productId, quantity }: AddToCartParams, { dispatch, rejectWithValue }) => {
    try {
      // Optimistic update
      dispatch(cartActions.addItemOptimistic({ productId, quantity }));
      
      // Backend sync
      const response = await cartService.addItem(productId, quantity);
      
      // Confirm optimistic update
      dispatch(cartActions.confirmOptimisticUpdate(response.data));
      
      return response.data;
    } catch (error) {
      // Revert optimistic update
      dispatch(cartActions.revertOptimisticUpdate({ productId }));
      return rejectWithValue(error.response.data);
    }
  }
);

// Sync cart on page load
const syncCart = createAsyncThunk(
  'cart/sync',
  async (_, { getState }) => {
    const { auth } = getState() as RootState;
    
    if (auth.isAuthenticated) {
      const response = await cartService.getCart();
      return response.data;
    }
    
    // Load from localStorage for guest users
    const localCart = localStorage.getItem('guestCart');
    return localCart ? JSON.parse(localCart) : { items: [], total: 0 };
  }
);
```

### Data Flow Patterns

#### Component → Action → Reducer → Component
```typescript
// 1. Component dispatches action
const handleAddToCart = () => {
  dispatch(addToCart({ productId, quantity: 1 }));
};

// 2. Action creator makes API call
const addToCart = createAsyncThunk(/* ... */);

// 3. Reducer updates state
const cartSlice = createSlice({
  extraReducers: (builder) => {
    builder
      .addCase(addToCart.pending, (state) => {
        state.loading = true;
      })
      .addCase(addToCart.fulfilled, (state, action) => {
        state.items = action.payload.items;
        state.total = action.payload.total;
        state.loading = false;
      })
      .addCase(addToCart.rejected, (state, action) => {
        state.error = action.payload;
        state.loading = false;
      });
  }
});

// 4. Component receives updated state
const { items, loading, error } = useAppSelector(state => state.cart);
```

#### Error Handling Flow
```typescript
// Global error handler
const errorHandlerMiddleware: Middleware = (store) => (next) => (action) => {
  const result = next(action);
  
  if (action.type.endsWith('/rejected')) {
    const error = action.payload;
    
    // Handle specific error types
    if (error?.status === 401) {
      store.dispatch(logout());
      window.location.href = '/login';
    } else if (error?.status === 403) {
      store.dispatch(showAlert({ type: 'error', message: 'Access denied' }));
    } else {
      store.dispatch(showAlert({ 
        type: 'error', 
        message: error?.message || 'Something went wrong' 
      }));
    }
  }
  
  return result;
};
```

### Performance Optimizations

#### State Normalization
```typescript
// Normalized product state
interface ProductsState {
  byId: Record<string, Product>;
  allIds: string[];
  loading: boolean;
  error: string | null;
}

// Selectors for efficient data access
const selectProductById = (state: RootState, productId: string) => 
  state.products.byId[productId];

const selectAllProducts = createSelector(
  [(state: RootState) => state.products.byId, (state: RootState) => state.products.allIds],
  (byId, allIds) => allIds.map(id => byId[id])
);
```

#### Memoized Selectors
```typescript
// Expensive calculations memoized
const selectCartTotals = createSelector(
  [(state: RootState) => state.cart.items],
  (items) => {
    const subtotal = items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
    const tax = subtotal * 0.08; // 8% tax
    const shipping = subtotal > 50 ? 0 : 5.99;
    const total = subtotal + tax + shipping;
    
    return { subtotal, tax, shipping, total };
  }
);

// Filtered products with search
const selectFilteredProducts = createSelector(
  [
    selectAllProducts,
    (state: RootState) => state.products.filters,
    (state: RootState) => state.products.searchQuery
  ],
  (products, filters, searchQuery) => {
    return products
      .filter(product => 
        (!searchQuery || product.name.toLowerCase().includes(searchQuery.toLowerCase())) &&
        (!filters.category || product.category.id === filters.category) &&
        (product.price >= filters.minPrice && product.price <= filters.maxPrice)
      )
      .sort((a, b) => {
        switch (filters.sortBy) {
          case 'price':
            return filters.sortOrder === 'asc' ? a.price - b.price : b.price - a.price;
          case 'rating':
            return filters.sortOrder === 'asc' ? a.rating - b.rating : b.rating - a.rating;
          default:
            return 0;
        }
      });
  }
);
```

### Local Storage Integration

#### Persistence Strategy
```typescript
// Save critical state to localStorage
const persistMiddleware: Middleware = (store) => (next) => (action) => {
  const result = next(action);
  const state = store.getState() as RootState;
  
  // Persist auth tokens
  if (action.type.startsWith('auth/')) {
    if (state.auth.token) {
      localStorage.setItem('token', state.auth.token);
      localStorage.setItem('refreshToken', state.auth.refreshToken || '');
    } else {
      localStorage.removeItem('token');
      localStorage.removeItem('refreshToken');
    }
  }
  
  // Persist guest cart
  if (action.type.startsWith('cart/') && !state.auth.isAuthenticated) {
    localStorage.setItem('guestCart', JSON.stringify(state.cart));
  }
  
  // Persist user preferences
  if (action.type.startsWith('ui/')) {
    localStorage.setItem('userPreferences', JSON.stringify({
      theme: state.ui.theme,
      sidebarCollapsed: state.ui.sidebarCollapsed
    }));
  }
  
  return result;
};
```

### Real-time State Updates

#### WebSocket Integration
```typescript
// WebSocket connection management
const useWebSocket = () => {
  const dispatch = useAppDispatch();
  const { token } = useAppSelector(state => state.auth);
  
  useEffect(() => {
    if (!token) return;
    
    const ws = new WebSocket(`ws://localhost:3000/ws?token=${token}`);
    
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      
      switch (message.type) {
        case 'STOCK_UPDATE':
          dispatch(updateProductStock(message.data));
          break;
        case 'ORDER_STATUS':
          dispatch(updateOrderStatus(message.data));
          break;
        case 'CART_SYNC':
          dispatch(syncCartFromServer(message.data));
          break;
        default:
          console.log('Unknown message type:', message.type);
      }
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      dispatch(showAlert({ type: 'error', message: 'Connection lost' }));
    };
    
    return () => {
      ws.close();
    };
  }, [token, dispatch]);
};
```

## Navigation Patterns

### Programmatic Navigation
```typescript
// Navigation helper hooks
const useNavigateWithAuth = () => {
  const navigate = useNavigate();
  const { isAuthenticated } = useAppSelector(state => state.auth);
  
  return (to: string, requireAuth = false) => {
    if (requireAuth && !isAuthenticated) {
      navigate('/login', { state: { from: to } });
    } else {
      navigate(to);
    }
  };
};

// Navigation with state preservation
const useNavigateWithFilters = () => {
  const navigate = useNavigate();
  const location = useLocation();
  
  return (filters: ProductFilters) => {
    const searchParams = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) searchParams.set(key, String(value));
    });
    
    navigate(`${location.pathname}?${searchParams.toString()}`);
  };
};
```

### Route State Management
```typescript
// Preserve scroll position
const useScrollRestoration = () => {
  const location = useLocation();
  
  useEffect(() => {
    // Save scroll position before navigation
    const saveScrollPosition = () => {
      sessionStorage.setItem(
        `scroll-${location.pathname}`,
        JSON.stringify({ x: window.scrollX, y: window.scrollY })
      );
    };
    
    // Restore scroll position after navigation
    const restoreScrollPosition = () => {
      const savedPosition = sessionStorage.getItem(`scroll-${location.pathname}`);
      if (savedPosition) {
        const { x, y } = JSON.parse(savedPosition);
        window.scrollTo(x, y);
      } else {
        window.scrollTo(0, 0);
      }
    };
    
    window.addEventListener('beforeunload', saveScrollPosition);
    restoreScrollPosition();
    
    return () => {
      window.removeEventListener('beforeunload', saveScrollPosition);
    };
  }, [location.pathname]);
};
```