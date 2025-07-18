import { useEffect, lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import { Provider } from 'react-redux';
import { store } from './store';
import { useAppDispatch, useAppSelector } from './store';
import { getCurrentUser, logout } from './store/slices/authSlice';
import { setGlobalLogoutCallback } from './services/api';

// Layout Components
import Header from './components/header/Header';
import Footer from './components/footer/Footer';

// Lazy load components for better performance
const Home = lazy(() => import('./components/home/Home'));
const ProductList = lazy(() => import('./components/products/ProductList'));
const ProductDetail = lazy(() => import('./components/products/ProductDetail'));
const Cart = lazy(() => import('./components/cart/Cart'));
const Wishlist = lazy(() => import('./components/wishlist/Wishlist'));
const Login = lazy(() => import('./components/auth/Login'));
const Register = lazy(() => import('./components/auth/Register'));
const ForgotPassword = lazy(() => import('./components/auth/ForgotPassword'));
const UserProfile = lazy(() => import('./components/profile/UserProfile'));
const OrdersPage = lazy(() => import('./pages/OrdersPage'));
const HotDeals = lazy(() => import('./components/deals/HotDeals'));
const AdminLayout = lazy(() => import('./components/admin/AdminLayout'));

// Shared Components
import ToastContainer from './components/shared/ToastContainer';
import LoadingSpinner from './components/shared/LoadingSpinner';
import Unauthorized from './components/shared/Unauthorized';
import StockNotifications from './components/shared/StockNotifications';
import ScrollToTop from './components/shared/ScrollToTop';
import ProtectedRoute from './components/shared/ProtectedRoute';

// Nova AI Widget
import NovaAIWidget from './components/ai-widget/NovaAIWidget';

function AppRouterContent() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, token } = useAppSelector((state) => state.auth);
  const { loading } = useAppSelector((state) => state.ui);

  useEffect(() => {
    // Set up global logout callback for API interceptor
    setGlobalLogoutCallback(() => {
      console.log('🔄 Global logout triggered by API 401 error');
      dispatch(logout());
      navigate('/login', { replace: true });
    });
  }, [dispatch, navigate]);

  useEffect(() => {
    // If we have a token but no user data or not authenticated, fetch current user
    if (token && !isAuthenticated) {
      console.log('🔄 Token found but not authenticated, fetching current user...');
      console.log('🔄 This getCurrentUser call might clear auth state if it fails!');
      dispatch(getCurrentUser());
    }
  }, [dispatch, token, isAuthenticated]);

  return (
    <>
      <ScrollToTop />
      <div className="min-h-screen flex flex-col">
        <Header />
        
        <main className="flex-grow">
          <Suspense fallback={<LoadingSpinner />}>
            <Routes>
              {/* Public Routes */}
              <Route path="/" element={<Home />} />
              <Route path="/products" element={<ProductList />} />
              <Route path="/products/:slug" element={<ProductDetail />} />
              <Route path="/deals" element={<HotDeals />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/forgot-password" element={<ForgotPassword />} />
              
              {/* Protected Routes */}
              <Route 
                path="/cart" 
                element={
                  <ProtectedRoute requireAuth={false}>
                    <Cart />
                  </ProtectedRoute>
                } 
              />
              <Route 
                path="/wishlist" 
                element={
                  <ProtectedRoute>
                    <Wishlist />
                  </ProtectedRoute>
                } 
              />
              <Route 
                path="/profile" 
                element={
                  <ProtectedRoute>
                    <UserProfile />
                  </ProtectedRoute>
                } 
              />
              <Route 
                path="/orders" 
                element={
                  <ProtectedRoute>
                    <OrdersPage />
                  </ProtectedRoute>
                } 
              />
              
              {/* Admin Routes */}
              <Route 
                path="/admin/*" 
                element={
                  <ProtectedRoute requiredRoles={['admin']}>
                    <AdminLayout />
                  </ProtectedRoute>
                } 
              />
              
              {/* Utility Routes */}
              <Route path="/unauthorized" element={<Unauthorized />} />
              
              {/* Catch all route */}
              <Route path="*" element={<div className="text-center p-8 text-[var(--text-primary)]">Page Not Found</div>} />
            </Routes>
          </Suspense>
        </main>
        
        <Footer />
        
        {/* Global Components */}
        <ToastContainer />
        {loading && <LoadingSpinner />}
        
        {/* Real-time Stock Notifications - Only show when authenticated */}
        {isAuthenticated && (
          <StockNotifications 
            productIds={['1', '2', '3', '4', '5']} // Track top products
            position="top-right"
            maxNotifications={3}
          />
        )}

        {/* Nova AI Widget - Intelligent Chat Assistant */}
        {(import.meta.env.VITE_NOVA_AI_ENABLED === 'true' || import.meta.env.VITE_NOVA_AI_ENABLED === undefined) && (
          <NovaAIWidget
            position="bottom-right"
            theme="auto"
            proactiveEngagement={{
              enabled: true,
              delaySeconds: parseInt(import.meta.env.VITE_NOVA_AI_PROACTIVE_DELAY) || 30,
              message: "Hi! I'm your AI shopping assistant. Need help finding something?"
            }}
            config={{
              apiUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api',
              websocketUrl: import.meta.env.VITE_WS_URL || 'ws://localhost:3001',
              maxRetries: parseInt(import.meta.env.VITE_NOVA_AI_MAX_RETRIES) || 3,
              reconnectDelay: parseInt(import.meta.env.VITE_NOVA_AI_RECONNECT_DELAY) || 5000
            }}
            branding={{
              logo: '/Flux_Dev_a_surreal_and_vibrant_cinematic_photograph_featuring__0.jpg',
              primaryColor: import.meta.env.VITE_NOVA_AI_PRIMARY_COLOR || '#3B82F6',
              secondaryColor: import.meta.env.VITE_NOVA_AI_SECONDARY_COLOR || '#1E40AF',
              companyName: import.meta.env.VITE_NOVA_AI_COMPANY_NAME || 'Nova AI'
            }}
          />
        )}
      </div>
    </>
  );
}

function AppContent() {
  return (
    <Router>
      <AppRouterContent />
    </Router>
  );
}

function App() {
  return (
    <Provider store={store}>
      <AppContent />
    </Provider>
  );
}

export default App;