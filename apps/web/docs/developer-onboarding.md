# Developer Onboarding Guide

## Quick Start Checklist

### Prerequisites
- [ ] Node.js 18+ installed
- [ ] Git configured
- [ ] Access to backend API (running or documentation)
- [ ] Environment variables configured
- [ ] Code editor with TypeScript support

### Initial Setup (15 minutes)

```bash
# 1. Clone the repository
git clone <repository-url>
cd retail-system-react

# 2. Install dependencies
npm install

# 3. Configure environment
cp .env.example .env
# Edit .env with your backend API URL

# 4. Start development server
npm run dev

# 5. Verify TypeScript compilation
npx tsc -b

# 6. Run linting
npm run lint
```

### Environment Configuration

```bash
# .env file
VITE_API_BASE_URL=http://localhost:3000/api
VITE_WS_URL=ws://localhost:3000/ws
VITE_UPLOAD_MAX_SIZE=5242880
VITE_ENABLE_DEV_TOOLS=true
```

## Architecture Overview (10 minutes)

### Project Structure
```
src/
├── components/          # React components organized by feature
│   ├── admin/          # Admin dashboard components
│   ├── auth/           # Authentication components
│   ├── cart/           # Shopping cart functionality
│   ├── products/       # Product catalog components
│   └── shared/         # Reusable UI components
├── hooks/              # Custom React hooks
├── services/           # API integration layer
├── store/              # Redux state management
│   └── slices/         # Redux Toolkit slices
├── types/              # TypeScript type definitions
└── utils/              # Utility functions
```

### Key Technologies
- **React 19** with TypeScript
- **Redux Toolkit** for state management
- **React Router** for navigation
- **Tailwind CSS** for styling
- **Axios** for API calls
- **Vite** for development and building

## Backend Integration (20 minutes)

### API Service Layer

All API calls go through the service layer in `src/services/`:

```typescript
// Example: Adding a new API endpoint
// src/services/productService.ts

import { api } from './api';

export const productService = {
  // Get products with filters
  getProducts: (filters: ProductFilters) => 
    api.get('/products', { params: filters }),
  
  // Get single product
  getProduct: (id: string) => 
    api.get(`/products/${id}`),
  
  // Create product (admin)
  createProduct: (productData: CreateProductRequest) =>
    api.post('/admin/products', productData),
};
```

### Authentication Flow

The app uses JWT tokens with automatic refresh:

```typescript
// src/services/api.ts handles:
// 1. Token injection in request headers
// 2. Automatic token refresh on 401 errors
// 3. Redirect to login on refresh failure

// Usage in components:
const { isAuthenticated, user } = useAppSelector(state => state.auth);
```

### Error Handling

All API errors follow a standardized format:

```typescript
// Error response structure
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "field": "email"
  }
}

// Handle in components:
.catch(error => {
  dispatch(showAlert({
    type: 'error',
    message: error.response?.data?.error?.message || 'Something went wrong'
  }));
});
```

## State Management (15 minutes)

### Redux Store Structure

```typescript
// State slices and their responsibilities:
├── authSlice       # User authentication, roles, permissions
├── cartSlice       # Shopping cart items and totals
├── productsSlice   # Product catalog and search
├── wishlistSlice   # User wishlist
└── uiSlice         # Loading states, modals, alerts
```

### Adding New State

```typescript
// 1. Create slice
// src/store/slices/newFeatureSlice.ts
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

export const fetchNewData = createAsyncThunk(
  'newFeature/fetchData',
  async (params: any) => {
    const response = await newFeatureService.getData(params);
    return response.data;
  }
);

const newFeatureSlice = createSlice({
  name: 'newFeature',
  initialState: {
    data: [],
    loading: false,
    error: null
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchNewData.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchNewData.fulfilled, (state, action) => {
        state.data = action.payload;
        state.loading = false;
      })
      .addCase(fetchNewData.rejected, (state, action) => {
        state.error = action.error.message;
        state.loading = false;
      });
  }
});

export default newFeatureSlice.reducer;

// 2. Add to store
// src/store/index.ts
import newFeatureReducer from './slices/newFeatureSlice';

export const store = configureStore({
  reducer: {
    // ... existing reducers
    newFeature: newFeatureReducer,
  },
});

// 3. Use in components
const { data, loading, error } = useAppSelector(state => state.newFeature);
const dispatch = useAppDispatch();

useEffect(() => {
  dispatch(fetchNewData(params));
}, []);
```

## Component Development (15 minutes)

### Component Structure

Follow this pattern for new components:

```typescript
// src/components/feature/ComponentName.tsx

import React, { useEffect, useState } from 'react';
import { useAppSelector, useAppDispatch } from '../../store';

interface ComponentNameProps {
  // Define props with TypeScript
  id: string;
  onAction?: (data: any) => void;
}

const ComponentName: React.FC<ComponentNameProps> = ({ id, onAction }) => {
  // Local state for UI-only data
  const [localState, setLocalState] = useState('');
  
  // Global state from Redux
  const { data, loading, error } = useAppSelector(state => state.feature);
  const dispatch = useAppDispatch();
  
  // Effects for data fetching
  useEffect(() => {
    dispatch(fetchData(id));
  }, [id, dispatch]);
  
  // Event handlers
  const handleAction = () => {
    // Business logic
    onAction?.(data);
  };
  
  // Loading and error states
  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;
  
  return (
    <div className="component-container">
      {/* Component JSX */}
    </div>
  );
};

export default ComponentName;
```

### Styling Guidelines

Use Tailwind CSS classes with these conventions:

```typescript
// Layout classes first, then styling
<div className="flex items-center justify-between p-4 bg-white rounded-lg shadow-md">
  <h2 className="text-xl font-semibold text-gray-800">Title</h2>
  <button className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
    Action
  </button>
</div>

// Use component classes for consistency
<Button variant="primary" size="lg">Submit</Button>
<Card className="p-6">Content</Card>
```

### Error Boundaries

Wrap feature areas with error boundaries:

```typescript
<ErrorBoundary>
  <ProductList />
</ErrorBoundary>
```

## Testing Strategy (10 minutes)

### Current Testing Setup
- **No test framework currently configured**
- **Recommended**: Jest + React Testing Library or Vitest

### Adding Tests

```bash
# Install testing dependencies
npm install --save-dev @testing-library/react @testing-library/jest-dom vitest

# Create test file
# src/components/__tests__/ComponentName.test.tsx
import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { store } from '../../store';
import ComponentName from '../ComponentName';

const renderWithProvider = (component: React.ReactElement) => {
  return render(
    <Provider store={store}>
      {component}
    </Provider>
  );
};

describe('ComponentName', () => {
  it('renders correctly', () => {
    renderWithProvider(<ComponentName id="test" />);
    expect(screen.getByText('Expected Text')).toBeInTheDocument();
  });
});
```

## Common Development Tasks

### Adding a New Page Component

```typescript
// 1. Create component
// src/components/newfeature/NewFeaturePage.tsx

// 2. Add route
// src/App.tsx
<Route path="/new-feature" element={<NewFeaturePage />} />

// 3. Add navigation link
// src/components/header/Header.tsx
<NavLink to="/new-feature">New Feature</NavLink>

// 4. Add to type definitions if needed
// src/types/newfeature.ts
```

### Adding API Integration

```typescript
// 1. Define types
// src/types/newfeature.ts
export interface NewFeatureData {
  id: string;
  name: string;
  // ... other fields
}

// 2. Create service
// src/services/newFeatureService.ts
export const newFeatureService = {
  getAll: () => api.get('/new-features'),
  getById: (id: string) => api.get(`/new-features/${id}`),
  create: (data: CreateNewFeatureRequest) => api.post('/new-features', data),
  update: (id: string, data: UpdateNewFeatureRequest) => 
    api.put(`/new-features/${id}`, data),
  delete: (id: string) => api.delete(`/new-features/${id}`),
};

// 3. Add to Redux slice (see state management section)

// 4. Use in components
const { data, loading } = useAppSelector(state => state.newFeature);
```

### Adding Real-time Features

```typescript
// 1. Add WebSocket event handling
// src/hooks/useWebSocket.ts
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  switch (message.type) {
    case 'NEW_FEATURE_UPDATE':
      dispatch(updateNewFeatureData(message.data));
      break;
  }
};

// 2. Add reducer case for real-time updates
// src/store/slices/newFeatureSlice.ts
reducers: {
  updateRealTimeData: (state, action) => {
    // Update state with real-time data
  }
}
```

## Debugging Tips

### Redux DevTools

```typescript
// Enable Redux DevTools in development
// Already configured in src/store/index.ts

// Use browser extension:
// 1. Install Redux DevTools Extension
// 2. Open DevTools → Redux tab
// 3. Inspect actions and state changes
```

### Network Debugging

```typescript
// API calls are logged in development
// Check Network tab in DevTools for:
// - Request/response data
// - Authentication headers
// - Error responses

// Add logging for debugging:
console.log('API Response:', response.data);
console.log('Current State:', store.getState());
```

### TypeScript Errors

```bash
# Check TypeScript compilation
npx tsc -b

# Common fixes:
# 1. Add type definitions for props
# 2. Import types from correct modules
# 3. Use type assertions when necessary: (data as MyType)
```

## Performance Best Practices

### Component Optimization

```typescript
// Use React.memo for expensive components
const ExpensiveComponent = React.memo(({ data }) => {
  // Component logic
});

// Use useMemo for expensive calculations
const processedData = useMemo(() => {
  return data.map(item => expensiveCalculation(item));
}, [data]);

// Use useCallback for event handlers
const handleClick = useCallback(() => {
  onAction(id);
}, [id, onAction]);
```

### Bundle Optimization

```typescript
// Lazy load route components
const AdminDashboard = lazy(() => import('./components/admin/AdminDashboard'));

// Use dynamic imports for large dependencies
const loadChartLibrary = async () => {
  const { Chart } = await import('chart.js');
  return Chart;
};
```

## Team Collaboration

### Code Review Checklist

- [ ] TypeScript types are properly defined
- [ ] Error handling is implemented
- [ ] Loading states are managed
- [ ] Component is properly tested
- [ ] API integration follows service layer pattern
- [ ] State management uses Redux patterns
- [ ] UI follows design system
- [ ] Accessibility requirements met

### Git Workflow

```bash
# Feature branch workflow
git checkout -b feature/new-feature-name
git add .
git commit -m "feat: add new feature implementation"
git push origin feature/new-feature-name

# Create PR for review
```

### Communication

- **API Changes**: Coordinate with backend team before implementing
- **State Changes**: Document new Redux slices and actions
- **Component Changes**: Update component documentation
- **Type Changes**: Ensure backward compatibility

## Troubleshooting Common Issues

### Build Errors

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Check TypeScript configuration
npx tsc -b

# Verify environment variables
echo $VITE_API_BASE_URL
```

### API Integration Issues

```typescript
// Check API service configuration
console.log('API Base URL:', import.meta.env.VITE_API_BASE_URL);

// Verify authentication
const token = localStorage.getItem('token');
console.log('Auth Token:', token);

// Test API endpoint manually
curl -H "Authorization: Bearer $TOKEN" $API_URL/endpoint
```

### State Management Issues

```typescript
// Check Redux store state
console.log('Current State:', store.getState());

// Verify actions are dispatched
dispatch(actionCreator()); // Should appear in Redux DevTools

// Check selectors
const selectedData = useAppSelector(state => state.feature.data);
console.log('Selected Data:', selectedData);
```

## Next Steps

After completing onboarding:

1. **Review existing components** to understand patterns
2. **Check open issues** for good first tasks
3. **Set up testing environment** if tests are needed
4. **Coordinate with backend team** on API requirements
5. **Join team standups** for ongoing coordination

## Getting Help

- **Documentation**: Check `/docs` folder for detailed specifications
- **Code Examples**: Review existing similar components
- **Team Members**: Reach out for architecture questions
- **Issues**: Create GitHub issues for bugs or feature requests