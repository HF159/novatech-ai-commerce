# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

```bash
# Install dependencies
npm install

# Start development server with hot reload
npm run dev

# Build for production (includes TypeScript compilation)
npm run build

# Run linting
npm run lint

# Preview production build locally
npm run preview

# TypeScript compilation check
npx tsc -b
```

## Architecture Overview

This is a React-based e-commerce retail system built with TypeScript, Vite, and modern web technologies.

### Core Technologies
- **React 19** with TypeScript for UI components
- **Vite** for build tooling and development server
- **Redux Toolkit** for state management with slices pattern
- **React Router** for client-side routing
- **Tailwind CSS** for styling
- **Axios** for API communication

### State Management Structure
The application uses Redux Toolkit with the following slices:
- `authSlice` - Authentication state, user data, and role-based access
- `cartSlice` - Shopping cart functionality
- `productsSlice` - Product catalog management
- `wishlistSlice` - User wishlist functionality
- `uiSlice` - Global UI state (loading, modals, etc.)

### Authentication & Authorization
- JWT token-based authentication with refresh token support
- Role-based access control (RBAC) with admin/manager/user roles
- Permission-based authorization system
- `ProtectedRoute` component for route-level access control
- Token storage in localStorage with automatic refresh handling

### API Integration
- Centralized API configuration in `src/services/api.ts`
- Automatic token injection via axios interceptors
- Token refresh handling for expired sessions with automatic retry logic
- Base URL configurable via `VITE_API_BASE_URL` environment variable
- Default API endpoint: `http://localhost:8000/api`
- 10-second timeout configured for all requests
- Automatic redirect to login on refresh token failure

### Component Architecture
- **Layout Components**: Header, Footer, AdminLayout with responsive sidebar
- **Feature Components**: Organized by domain (auth, cart, products, admin, etc.)
- **Shared Components**: Reusable UI components (LoadingSpinner, ToastContainer, ProtectedRoute, StockNotifications)
- **Admin Panel**: Separate layout with role-based access to dashboard, products, orders, customers, and analytics
- **Global Features**: Real-time stock notifications, scroll-to-top functionality, toast notifications

### Routing Structure
- Public routes: Home, Product catalog, Product details, Cart, Wishlist, Auth
- Protected admin routes: `/admin/*` with nested routing for admin features
- Route protection via `ProtectedRoute` wrapper with role requirements

### Type System
- Centralized type definitions in `src/types/`
- Separate type files for different domains (product, user, wishlist)
- Redux store types exported for typed hooks (`useAppSelector`, `useAppDispatch`)

### Service Layer
Domain-specific services in `src/services/`:
- `authService` - Authentication operations
- `cartService` - Cart management
- `productService` - Product CRUD operations
- `wishlistService` - Wishlist functionality

### Key Development Patterns
- Custom Redux hooks (`useAppSelector`, `useAppDispatch`) for type safety
- Component-level state management for UI-specific state
- Service layer abstraction for API calls
- Token-based authentication with automatic refresh
- Role and permission-based component rendering

### Testing
- No test framework is currently configured
- To add testing, consider Jest + React Testing Library or Vitest
- Run `npx tsc -b` to check TypeScript compilation without testing

### Environment Variables
- `VITE_API_BASE_URL`: API base URL (defaults to `http://localhost:8000/api`)
- Other environment variables should be prefixed with `VITE_` to be accessible in the client

### Important Notes
- The project uses React 19 with modern features
- TypeScript is configured with project references (tsconfig.app.json, tsconfig.node.json)
- Tailwind CSS is used for styling with plugins for forms and typography
- ESLint is configured with React hooks and TypeScript rules with latest recommended settings
- Redux store includes persistence configuration but serializable check ignores persist actions
- No testing framework is currently set up