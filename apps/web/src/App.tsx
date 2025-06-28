import { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Provider } from 'react-redux';
import { store } from './store';
import { useAppDispatch, useAppSelector } from './store';
import { getCurrentUser } from './store/slices/authSlice';

// Layout Components
import Header from './components/header/Header';
import Footer from './components/footer/Footer';

// Page Components
import Home from './components/home/Home';
import ProductList from './components/products/ProductList';
import ProductDetail from './components/products/ProductDetail';
import Cart from './components/cart/Cart';
import Wishlist from './components/wishlist/Wishlist';
import Login from './components/auth/Login';
import Register from './components/auth/Register';
import UserProfile from './components/profile/UserProfile';
import HotDeals from './components/deals/HotDeals';

// Admin Components
import AdminLayout from './components/admin/AdminLayout';

// Shared Components
import ToastContainer from './components/shared/ToastContainer';
import LoadingSpinner from './components/shared/LoadingSpinner';
import Unauthorized from './components/shared/Unauthorized';
import StockNotifications from './components/shared/StockNotifications';
import ScrollToTop from './components/shared/ScrollToTop';

function AppContent() {
  const dispatch = useAppDispatch();
  const { isAuthenticated, token } = useAppSelector((state) => state.auth);
  const { loading } = useAppSelector((state) => state.ui);

  useEffect(() => {
    // Check for existing token and get user data
    if (token && !isAuthenticated) {
      dispatch(getCurrentUser());
    }
  }, [dispatch, token, isAuthenticated]);

  return (
    <Router>
      <ScrollToTop />
      <div className="min-h-screen flex flex-col">
        <Header />
        
        <main className="flex-grow">
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<Home />} />
            <Route path="/products" element={<ProductList />} />
            <Route path="/products/:id" element={<ProductDetail />} />
            <Route path="/cart" element={<Cart />} />
            <Route path="/wishlist" element={<Wishlist />} />
            <Route path="/deals" element={<HotDeals />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/profile" element={<UserProfile />} />
            
            {/* Admin Routes */}
            <Route path="/admin/*" element={<AdminLayout />} />
            
            {/* Utility Routes */}
            <Route path="/unauthorized" element={<Unauthorized />} />
            
            {/* Catch all route */}
            <Route path="*" element={<div className="text-center p-8 text-[var(--text-primary)]">Page Not Found</div>} />
          </Routes>
        </main>
        
        <Footer />
        
        {/* Global Components */}
        <ToastContainer />
        {loading && <LoadingSpinner />}
        
        {/* Real-time Stock Notifications */}
        <StockNotifications 
          productIds={['1', '2', '3', '4', '5']} // Track top products
          position="top-right"
          maxNotifications={3}
        />
      </div>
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