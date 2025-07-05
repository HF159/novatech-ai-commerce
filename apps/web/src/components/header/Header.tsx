import React, { useState, useMemo, useEffect, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { logout } from '../../store/slices/authSlice';
import EnhancedSearch from '../search/EnhancedSearch';

const Header: React.FC = () => {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAppSelector((state) => state.auth);
  const { items: cartItems } = useAppSelector((state) => state.cart);
  const { items: wishlistItems } = useAppSelector((state) => state.wishlist);
  
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [showMobileSearch, setShowMobileSearch] = useState(false);
  const [showCategoriesMenu, setShowCategoriesMenu] = useState(false);
  const categoriesRef = useRef<HTMLDivElement>(null);

  // Check if user has admin role (flexible role name checking)
  const isAdmin = useMemo(() => {
    if (!user?.roles) return false;
    
    const adminRoleNames = ['admin', 'Admin', 'ADMIN', 'administrator', 'Administrator'];
    const hasAdminRole = user.roles.some(role => 
      adminRoleNames.includes(role.name) || 
      role.permissions?.includes('*') ||
      role.permissions?.includes('admin:*')
    );
    
    // Debug admin role detection in development
    if (import.meta.env.DEV) {
      console.log('🔍 Admin Role Debug:', {
        userRoles: user.roles,
        hasAdminRole,
        rolenames: user.roles.map(role => role.name),
        permissions: user.roles.flatMap(role => role.permissions || []),
        isAuthenticated
      });
    }
    
    return hasAdminRole;
  }, [user, isAuthenticated]);

  const handleLogout = () => {
    dispatch(logout());
    setShowUserMenu(false);
    navigate('/');
  };

  // Close dropdowns when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (categoriesRef.current && !categoriesRef.current.contains(event.target as Node)) {
        setShowCategoriesMenu(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const cartItemsCount = useMemo(() => 
    cartItems.reduce((total, item) => total + item.quantity, 0), [cartItems]
  );
  const wishlistCount = useMemo(() => wishlistItems.length, [wishlistItems]);

  return (
    <>
      {/* Development Admin Debug Info */}
      {import.meta.env.DEV && isAuthenticated && (
        <div className="fixed bottom-4 left-4 z-50 bg-black/80 text-white text-xs p-2 rounded-lg border border-white/20">
          <div>User: {user?.firstName} {user?.lastName || 'Unknown'}</div>
          <div>Roles: {user?.roles?.map(r => r.name).join(', ') || 'None'}</div>
          <div className={`font-bold ${isAdmin ? 'text-green-400' : 'text-red-400'}`}>
            Admin Access: {isAdmin ? '✅ YES' : '❌ NO'}
          </div>
        </div>
      )}
      
      <header className="glass-dark sticky top-0 z-50 border-b border-white/10">
      <div className="container mx-auto px-4 lg:px-6">
        {/* Compact Top Bar - Hidden on mobile */}
        <div className="hidden md:flex justify-between items-center py-1.5 text-xs text-[var(--text-secondary)]">
          <div className="flex items-center space-x-3">
            <span className="flex items-center space-x-1">
              <svg className="w-3 h-3 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
              <span>Free shipping $50+</span>
            </span>
            <span className="text-white/20">•</span>
            <span className="flex items-center space-x-1">
              <svg className="w-3 h-3 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
              </svg>
              <span>Secure payment</span>
            </span>
          </div>
          <div className="flex items-center space-x-3">
            {!isAuthenticated ? (
              <>
                <Link to="/login" className="hover:text-[var(--accent-electric)] transition-all duration-300">
                  Sign In
                </Link>
                <span className="text-white/20">|</span>
                <Link to="/register" className="hover:text-[var(--accent-electric)] transition-all duration-300">
                  Register
                </Link>
              </>
            ) : (
              <div className="relative">
                <button
                  onClick={() => setShowUserMenu(!showUserMenu)}
                  className="flex items-center space-x-1 hover:text-[var(--accent-electric)] transition-all duration-300"
                >
                  <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                  <span>{user?.firstName}</span>
                </button>
                {showUserMenu && (
                  <div className="absolute right-0 mt-2 w-44 bg-[var(--bg-secondary)] border border-white/30 rounded-xl py-1 z-50 animate-fade-in-up backdrop-blur-xl">
                    <Link
                      to="/profile"
                      className="block px-3 py-1.5 text-xs text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                      onClick={() => setShowUserMenu(false)}
                    >
                      Profile
                    </Link>
                    <Link
                      to="/orders"
                      className="block px-3 py-1.5 text-xs text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                      onClick={() => setShowUserMenu(false)}
                    >
                      Orders
                    </Link>
                    {isAdmin && (
                      <>
                        <hr className="my-1 border-white/10" />
                        <Link
                          to="/admin"
                          className="block px-3 py-2 text-sm font-semibold bg-gradient-to-r from-purple-500/20 to-blue-500/20 text-purple-300 hover:text-white border border-purple-500/30 hover:border-purple-400 rounded-lg mx-2 my-1 transition-all duration-300 hover:scale-[1.02]"
                          onClick={() => setShowUserMenu(false)}
                        >
                          <div className="flex items-center space-x-2">
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            </svg>
                            <span>🔧 Admin Panel</span>
                            <span className="ml-auto text-xs bg-purple-500 text-white px-1.5 py-0.5 rounded-full">ADMIN</span>
                          </div>
                        </Link>
                      </>
                    )}
                    <hr className="my-1 border-white/10" />
                    <button
                      onClick={handleLogout}
                      className="block w-full text-left px-3 py-1.5 text-xs text-[var(--text-secondary)] hover:text-red-400 hover:bg-white/5 transition-all duration-300"
                    >
                      Sign Out
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Main Header */}
        <div className="flex items-center justify-between py-3">
          {/* Mobile Menu Button */}
          <button
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            className="md:hidden p-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-colors duration-300"
          >
            <div className="space-y-1">
              <div className={`w-5 h-0.5 bg-current transition-transform duration-300 ${isMobileMenuOpen ? 'rotate-45 translate-y-1.5' : ''}`}></div>
              <div className={`w-5 h-0.5 bg-current transition-opacity duration-300 ${isMobileMenuOpen ? 'opacity-0' : ''}`}></div>
              <div className={`w-5 h-0.5 bg-current transition-transform duration-300 ${isMobileMenuOpen ? '-rotate-45 -translate-y-1.5' : ''}`}></div>
            </div>
          </button>

          {/* Logo */}
          <div className="flex items-center flex-1 md:flex-initial">
            <Link to="/" className="flex items-center space-x-2 group mx-auto md:mx-0">
              <div className="relative">
                <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center transform group-hover:rotate-12 transition-all duration-500">
                  <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl blur-md opacity-30 group-hover:opacity-60 transition-all duration-500"></div>
              </div>
              <div>
                <h1 className="text-xl font-bold bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent">
                  TechNova
                </h1>
                <p className="text-xs text-[var(--text-secondary)] -mt-0.5">Tech Store</p>
              </div>
            </Link>
          </div>

          {/* Desktop Enhanced Search */}
          <div className="hidden md:flex flex-1 max-w-2xl mx-8">
            <EnhancedSearch
              placeholder="Search for products, brands, or categories..."
              className="w-full"
              onSearch={(query) => {
                navigate(`/products?q=${encodeURIComponent(query)}`);
              }}
            />
          </div>

          {/* Mobile Search Button */}
          <button
            onClick={() => setShowMobileSearch(!showMobileSearch)}
            className="md:hidden p-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-colors duration-300"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </button>

          {/* Action Buttons */}
          <div className="flex items-center space-x-1">
            {/* Admin Panel Button - Prominent for Admin Users */}
            {isAdmin && (
              <Link
                to="/admin"
                className="relative p-2 glass rounded-xl bg-gradient-to-r from-purple-500/20 to-blue-500/20 text-purple-300 hover:text-white border border-purple-500/30 hover:border-purple-400 transition-all duration-300 hover:scale-105 group"
                title="Admin Panel"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                <div className="absolute -top-1 -right-1 bg-gradient-to-r from-purple-500 to-blue-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center font-bold text-[10px]">
                  A
                </div>
              </Link>
            )}
            {/* Wishlist */}
            <Link
              to="/wishlist"
              className="relative p-2 glass rounded-xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-105 group"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
              </svg>
              {wishlistCount > 0 && (
                <span className="absolute -top-1 -right-1 bg-gradient-to-r from-pink-500 to-red-500 text-white text-xs rounded-full w-4 h-4 flex items-center justify-center font-bold text-[10px]">
                  {wishlistCount}
                </span>
              )}
            </Link>

            {/* Cart */}
            <Link
              to="/cart"
              className="relative p-2 glass rounded-xl text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 hover:scale-105 group"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m2.6 8L6 13M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v4a2 2 0 01-2 2H9a2 2 0 01-2-2v-4m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
              </svg>
              {cartItemsCount > 0 && (
                <span className="absolute -top-1 -right-1 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white text-xs rounded-full w-4 h-4 flex items-center justify-center font-bold text-[10px]">
                  {cartItemsCount}
                </span>
              )}
            </Link>
          </div>
        </div>

        {/* Mobile Enhanced Search */}
        {showMobileSearch && (
          <div className="md:hidden px-4 py-4 border-t border-white/10 animate-fade-in-up">
            <EnhancedSearch
              placeholder="Search products..."
              className="w-full"
              autoFocus
              onSearch={(query) => {
                navigate(`/products?q=${encodeURIComponent(query)}`);
              }}
              onClose={() => setShowMobileSearch(false)}
            />
          </div>
        )}

        {/* Desktop Navigation */}
        <nav className="hidden md:block py-2 border-t border-white/10">
          <div className="flex items-center justify-center space-x-6">
            {/* Categories Dropdown */}
            <div className="relative" ref={categoriesRef}>
              <button
                onClick={() => setShowCategoriesMenu(!showCategoriesMenu)}
                className="group flex items-center space-x-1 px-3 py-1.5 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] text-sm font-medium transition-all duration-300"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                </svg>
                <span>Categories</span>
                <svg className={`w-3 h-3 transition-transform duration-200 ${showCategoriesMenu ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              
              {/* Categories Dropdown Menu */}
              {showCategoriesMenu && (
                <div className="absolute top-full left-0 mt-2 w-48 bg-[var(--bg-secondary)] border border-white/30 rounded-xl py-2 z-50 animate-fade-in-up backdrop-blur-xl shadow-2xl">
                  <Link
                    to="/products?category=Laptops"
                    className="flex items-center space-x-3 px-4 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                    onClick={() => setShowCategoriesMenu(false)}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                    </svg>
                    <span>Laptops</span>
                  </Link>
                  <Link
                    to="/products?category=Smartphones"
                    className="flex items-center space-x-3 px-4 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                    onClick={() => setShowCategoriesMenu(false)}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z" />
                    </svg>
                    <span>Smartphones</span>
                  </Link>
                  <Link
                    to="/products?category=Gaming"
                    className="flex items-center space-x-3 px-4 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                    onClick={() => setShowCategoriesMenu(false)}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1.01M15 10h1.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <span>Gaming</span>
                  </Link>
                  <Link
                    to="/products?category=Audio"
                    className="flex items-center space-x-3 px-4 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                    onClick={() => setShowCategoriesMenu(false)}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z" />
                    </svg>
                    <span>Audio</span>
                  </Link>
                  <Link
                    to="/products?category=Accessories"
                    className="flex items-center space-x-3 px-4 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 transition-all duration-300"
                    onClick={() => setShowCategoriesMenu(false)}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v14a2 2 0 01-2 2h-4zM7 21h10a2 2 0 002-2v-9a2 2 0 00-2-2H9a2 2 0 00-2 2v9a2 2 0 002 2z" />
                    </svg>
                    <span>Accessories</span>
                  </Link>
                </div>
              )}
            </div>
            
            <span className="text-white/20">•</span>
            
            <Link
              to="/deals"
              className="group flex items-center space-x-1 px-3 py-1.5 bg-gradient-to-r from-red-500/20 to-pink-500/20 text-red-400 hover:text-red-300 text-sm font-medium transition-all duration-300 rounded-lg border border-red-500/30"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
              </svg>
              <span>Hot Deals</span>
            </Link>
          </div>
        </nav>

        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="md:hidden border-t border-white/10 animate-fade-in-up">
            <div className="px-4 py-6 space-y-6">
              {/* Mobile Categories */}
              <div>
                <h3 className="text-sm font-semibold text-[var(--text-primary)] mb-3">Categories</h3>
                <div className="space-y-2">
                  {[
                    { name: 'Laptops', icon: 'M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z' },
                    { name: 'Smartphones', icon: 'M12 18h.01M8 21h8a2 2 0 002-2V5a2 2 0 00-2-2H8a2 2 0 00-2 2v14a2 2 0 002 2z' },
                    { name: 'Gaming', icon: 'M14.828 14.828a4 4 0 01-5.656 0M9 10h1.01M15 10h1.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z' },
                    { name: 'Audio', icon: 'M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z' },
                    { name: 'Accessories', icon: 'M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v14a2 2 0 01-2 2h-4zM7 21h10a2 2 0 002-2v-9a2 2 0 00-2-2H9a2 2 0 00-2 2v9a2 2 0 002 2z' }
                  ].map((category) => (
                    <Link
                      key={category.name}
                      to={`/products?category=${category.name}`}
                      className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 rounded-lg transition-all duration-300"
                      onClick={() => setIsMobileMenuOpen(false)}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={category.icon} />
                      </svg>
                      <span className="text-sm font-medium">{category.name}</span>
                    </Link>
                  ))}
                </div>
              </div>

              {/* Mobile User Menu */}
              {isAuthenticated ? (
                <div>
                  <h3 className="text-sm font-semibold text-[var(--text-primary)] mb-3">Account</h3>
                  <div className="space-y-2">
                    <Link
                      to="/profile"
                      className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 rounded-lg transition-all duration-300"
                      onClick={() => setIsMobileMenuOpen(false)}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                      </svg>
                      <span className="text-sm font-medium">Profile</span>
                    </Link>
                    <Link
                      to="/orders"
                      className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 rounded-lg transition-all duration-300"
                      onClick={() => setIsMobileMenuOpen(false)}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l-1 12H6L5 9z" />
                      </svg>
                      <span className="text-sm font-medium">Orders</span>
                    </Link>
                    {isAdmin && (
                      <Link
                        to="/admin"
                        className="flex items-center justify-between px-4 py-3 bg-gradient-to-r from-purple-500/20 to-blue-500/20 text-purple-300 hover:text-white border border-purple-500/30 hover:border-purple-400 rounded-lg mx-2 my-2 transition-all duration-300 hover:scale-[1.02]"
                        onClick={() => setIsMobileMenuOpen(false)}
                      >
                        <div className="flex items-center space-x-3">
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                          </svg>
                          <span className="text-sm font-semibold">🔧 Admin Panel</span>
                        </div>
                        <span className="text-xs bg-purple-500 text-white px-2 py-1 rounded-full font-bold">ADMIN</span>
                      </Link>
                    )}
                    <button
                      onClick={() => {
                        handleLogout();
                        setIsMobileMenuOpen(false);
                      }}
                      className="flex items-center space-x-3 px-3 py-2 text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded-lg transition-all duration-300 w-full text-left"
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                      </svg>
                      <span className="text-sm font-medium">Sign Out</span>
                    </button>
                  </div>
                </div>
              ) : (
                <div>
                  <h3 className="text-sm font-semibold text-[var(--text-primary)] mb-3">Account</h3>
                  <div className="space-y-2">
                    <Link
                      to="/login"
                      className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 rounded-lg transition-all duration-300"
                      onClick={() => setIsMobileMenuOpen(false)}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                      </svg>
                      <span className="text-sm font-medium">Sign In</span>
                    </Link>
                    <Link
                      to="/register"
                      className="flex items-center space-x-3 px-3 py-2 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/5 rounded-lg transition-all duration-300"
                      onClick={() => setIsMobileMenuOpen(false)}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
                      </svg>
                      <span className="text-sm font-medium">Register</span>
                    </Link>
                  </div>
                </div>
              )}

              {/* Mobile Hot Deals */}
              <Link
                to="/deals"
                className="flex items-center justify-center space-x-2 bg-gradient-to-r from-red-500/20 to-pink-500/20 text-red-400 hover:text-red-300 py-3 rounded-xl border border-red-500/30 transition-all duration-300"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
                </svg>
                <span className="text-sm font-semibold">Hot Deals</span>
              </Link>
            </div>
          </div>
        )}
      </div>
    </header>
    </>
  );
};

export default Header;