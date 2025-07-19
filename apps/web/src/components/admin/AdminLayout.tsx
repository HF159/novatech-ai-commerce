import React, { useState } from 'react';
import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { useAppSelector, useAppDispatch } from '../../store';
import { logout } from '../../store/slices/authSlice';
import ProtectedRoute from '../shared/ProtectedRoute';
import ErrorBoundary from '../shared/ErrorBoundary';

// Admin Components
import AdminDashboard from './AdminDashboard';
import AdminProducts from './AdminProducts';
import AdminCategories from './AdminCategories';
import AdminOrders from './AdminOrders';
import AdminCustomers from './AdminCustomers';
import AdminCoupons from './AdminCoupons';
// Removed unused admin components
import AdminUsers from './AdminUsers';

const AdminLayout: React.FC = () => {
  const location = useLocation();
  const dispatch = useAppDispatch();
  const { user } = useAppSelector((state) => state.auth);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    dispatch(logout());
  };

  const navigation = [
    {
      name: 'Dashboard',
      href: '/admin',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
        </svg>
      ),
      gradient: 'from-blue-500 to-indigo-600',
    },
    {
      name: 'Products',
      href: '/admin/products',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
        </svg>
      ),
      gradient: 'from-[var(--accent-electric)] to-[var(--accent-purple)]',
    },
    {
      name: 'Categories',
      href: '/admin/categories',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
        </svg>
      ),
      gradient: 'from-orange-500 to-amber-600',
    },
    {
      name: 'Orders',
      href: '/admin/orders',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
        </svg>
      ),
      gradient: 'from-green-500 to-emerald-600',
    },
    {
      name: 'Customers',
      href: '/admin/customers',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
        </svg>
      ),
      gradient: 'from-purple-500 to-pink-600',
    },
    {
      name: 'Coupons',
      href: '/admin/coupons',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
        </svg>
      ),
      gradient: 'from-yellow-500 to-orange-600',
    },
    {
      name: 'Admin Users',
      href: '/admin/users',
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
        </svg>
      ),
      gradient: 'from-indigo-500 to-purple-600',
    },
  ];

  return (
    <ProtectedRoute requiredRoles={['admin', 'manager']}>
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] flex">
        {/* Background animated elements */}
        <div className="fixed inset-0 pointer-events-none overflow-hidden">
          <div className="absolute top-20 left-10 w-32 h-32 bg-gradient-to-br from-[var(--accent-electric)]/10 to-[var(--accent-purple)]/10 rounded-full blur-xl animate-floating"></div>
          <div className="absolute top-60 right-20 w-24 h-24 bg-gradient-to-br from-[var(--accent-purple)]/10 to-[var(--accent-pink)]/10 rounded-full blur-lg animate-floating" style={{animationDelay: '1s'}}></div>
          <div className="absolute bottom-40 left-1/4 w-40 h-40 bg-gradient-to-br from-[var(--accent-neon)]/5 to-[var(--accent-electric)]/5 rounded-full blur-2xl animate-floating" style={{animationDelay: '2s'}}></div>
        </div>

        {/* Mobile sidebar overlay */}
        {sidebarOpen && (
          <div
            className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Premium Sidebar */}
        <div className={`w-72 glass border-r border-white/10 backdrop-blur-xl transform transition-all duration-500 ease-in-out lg:translate-x-0 flex-shrink-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        } fixed lg:relative inset-y-0 left-0 z-50 lg:z-auto`}>
          <div className="flex flex-col h-full">
            {/* Premium Logo */}
            <div className="flex items-center justify-between p-8 border-b border-white/10">
              <Link to="/admin" className="flex items-center space-x-3 group">
                <div className="relative">
                  <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center transform group-hover:rotate-12 transition-all duration-500">
                    <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </div>
                  <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl blur-xl opacity-50 animate-pulse-glow"></div>
                </div>
                <div>
                  <h1 className="text-xl font-bold text-gradient">Admin Panel</h1>
                  <p className="text-xs text-[var(--text-secondary)] -mt-0.5">Management Center</p>
                </div>
              </Link>
              <button
                onClick={() => setSidebarOpen(false)}
                className="lg:hidden p-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:scale-110 transition-all duration-300"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            {/* Premium Navigation */}
            <nav className="flex-1 p-6 space-y-3">
              {navigation.map((item, index) => {
                const isActive = location.pathname === item.href || 
                  (item.href !== '/admin' && location.pathname.startsWith(item.href));
                
                return (
                  <Link
                    key={item.name}
                    to={item.href}
                    className={`group flex items-center space-x-4 px-4 py-4 rounded-2xl transition-all duration-300 hover:scale-105 animate-fade-in-left ${
                      isActive
                        ? 'glass border border-[var(--accent-electric)]/30 text-[var(--accent-electric)] shadow-lg backdrop-blur-xl'
                        : 'text-[var(--text-secondary)] hover:glass hover:border-white/20 hover:text-[var(--text-primary)] hover:backdrop-blur-sm'
                    }`}
                    style={{ animationDelay: `${index * 0.1}s` }}
                  >
                    <div className={`w-10 h-10 rounded-xl flex items-center justify-center transition-all duration-300 ${
                      isActive
                        ? `bg-gradient-to-br ${item.gradient} text-white shadow-lg`
                        : 'bg-white/10 group-hover:bg-white/20'
                    }`}>
                      {item.icon}
                    </div>
                    <span className="font-semibold text-base">{item.name}</span>
                    {isActive && (
                      <div className="ml-auto w-2 h-2 bg-[var(--accent-electric)] rounded-full animate-pulse"></div>
                    )}
                  </Link>
                );
              })}
            </nav>

            {/* Premium User Section */}
            <div className="p-6 border-t border-white/10">
              <div className="glass rounded-2xl p-4 border border-white/10 mb-4">
                <div className="flex items-center space-x-3 mb-4">
                  <div className="relative">
                    <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center">
                      <span className="text-white font-bold text-lg">
                        {user?.firstName?.charAt(0)}{user?.lastName?.charAt(0)}
                      </span>
                    </div>
                    <div className="absolute -top-1 -right-1 w-4 h-4 bg-green-500 border-2 border-white rounded-full animate-pulse"></div>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="font-bold text-[var(--text-primary)] truncate">
                      {user?.firstName} {user?.lastName}
                    </div>
                    <div className="text-sm text-[var(--text-secondary)] capitalize">{user?.roles[0]?.name}</div>
                  </div>
                </div>
                
                <div className="space-y-2">
                  <Link
                    to="/"
                    className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/10 rounded-xl transition-all duration-300 group"
                  >
                    <svg className="w-4 h-4 group-hover:scale-110 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
                    </svg>
                    <span className="text-sm font-medium">Back to Store</span>
                  </Link>
                  
                  <button
                    onClick={handleLogout}
                    className="w-full flex items-center space-x-3 px-3 py-2 text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded-xl transition-all duration-300 group"
                  >
                    <svg className="w-4 h-4 group-hover:scale-110 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                    </svg>
                    <span className="text-sm font-medium">Logout</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Main Content Area */}
        <div className="flex-1 min-h-screen flex flex-col">
          {/* Premium Top Bar */}
          <div className="glass border-b border-white/10 backdrop-blur-xl sticky top-0 z-30">
            <div className="flex items-center justify-between px-8 py-6">
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setSidebarOpen(true)}
                  className="lg:hidden p-3 glass rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:scale-110 transition-all duration-300"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>

                <div>
                  <h1 className="text-3xl font-bold text-gradient leading-tight">
                    {navigation.find(item => {
                      return location.pathname === item.href || 
                        (item.href !== '/admin' && location.pathname.startsWith(item.href));
                    })?.name || 'Admin Dashboard'}
                  </h1>
                  <p className="text-[var(--text-secondary)] text-sm">
                    Manage your retail system with premium controls
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-3">
                <button className="p-3 glass rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:scale-110 transition-all duration-300 group">
                  <svg className="w-5 h-5 group-hover:rotate-90 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-5 5v-5zM4 19h6v-6H4v6zM16 3h5v5h-5V3zM4 3h6v6H4V3z" />
                  </svg>
                </button>
                
                <button className="p-3 glass rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:scale-110 transition-all duration-300 group relative">
                  <svg className="w-5 h-5 group-hover:scale-110 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-5 5v-5zM9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <div className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                </button>

                <div className="hidden sm:flex items-center space-x-2 glass rounded-2xl px-4 py-2 border border-white/20">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                  <span className="text-sm text-[var(--text-secondary)]">System Online</span>
                </div>
              </div>
            </div>
          </div>

          {/* Page Content */}
          <div className="flex-1 p-8 overflow-auto">
            <Routes>
              <Route path="/" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Dashboard Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the admin dashboard. Please try refreshing the page.</p>
                    <button 
                      onClick={() => window.location.reload()} 
                      className="btn-primary px-4 py-2"
                    >
                      🔄 Refresh
                    </button>
                  </div>
                }>
                  <AdminDashboard />
                </ErrorBoundary>
              } />
              <Route path="/products" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Products Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the products page. Please try refreshing.</p>
                    <button onClick={() => window.location.reload()} className="btn-primary px-4 py-2">🔄 Refresh</button>
                  </div>
                }>
                  <AdminProducts />
                </ErrorBoundary>
              } />
              <Route path="/categories" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Categories Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the categories page. Please try refreshing.</p>
                    <button onClick={() => window.location.reload()} className="btn-primary px-4 py-2">🔄 Refresh</button>
                  </div>
                }>
                  <AdminCategories />
                </ErrorBoundary>
              } />
              <Route path="/orders" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Orders Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the orders page. Please try refreshing.</p>
                    <button onClick={() => window.location.reload()} className="btn-primary px-4 py-2">🔄 Refresh</button>
                  </div>
                }>
                  <AdminOrders />
                </ErrorBoundary>
              } />
              <Route path="/customers" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Customers Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the customers page. Please try refreshing.</p>
                    <button onClick={() => window.location.reload()} className="btn-primary px-4 py-2">🔄 Refresh</button>
                  </div>
                }>
                  <AdminCustomers />
                </ErrorBoundary>
              } />
              <Route path="/coupons" element={
                <ErrorBoundary fallback={
                  <div className="p-8 text-center">
                    <h2 className="text-xl font-bold text-[var(--text-primary)] mb-4">Coupons Error</h2>
                    <p className="text-[var(--text-secondary)] mb-4">Unable to load the coupons page. Please try refreshing.</p>
                    <button onClick={() => window.location.reload()} className="btn-primary px-4 py-2">🔄 Refresh</button>
                  </div>
                }>
                  <AdminCoupons />
                </ErrorBoundary>
              } />
              <Route path="/users" element={<AdminUsers />} />
            </Routes>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
};

export default AdminLayout;