import React, { useState, useEffect, useCallback } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { Card, Button, LoadingSpinner } from '../shared';
import { formatPrice } from '../../utils';
import { adminService } from '../../services/adminService';

const AdminCustomers: React.FC = () => {
  const dispatch = useAppDispatch();
  
  const [customers, setCustomers] = useState<any[]>([]);
  const [totalCustomers, setTotalCustomers] = useState(0);
  const [loadingCustomers, setLoadingCustomers] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [searchQuery, setSearchQuery] = useState(''); // This will be used for API calls
  const [sortBy, setSortBy] = useState('createdAt');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(12);
  const [selectedCustomer, setSelectedCustomer] = useState<any>(null);
  const [showCustomerModal, setShowCustomerModal] = useState(false);

  const fetchAdminCustomers = useCallback(async () => {
    setLoadingCustomers(true);
    try {
      const response = await adminService.getCustomers({
        page: currentPage,
        limit: itemsPerPage,
        search: searchQuery
      });
      setCustomers(response.customers);
      setTotalCustomers(response.total);
    } catch (error) {
      console.error('Failed to fetch admin customers:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to load customers. Please try again.',
      }));
    } finally {
      setLoadingCustomers(false);
    }
  }, [currentPage, searchQuery, sortBy, sortOrder, itemsPerPage, dispatch]);

  useEffect(() => {
    fetchAdminCustomers();
  }, [fetchAdminCustomers]);

  // Reset to page 1 when filters change
  useEffect(() => {
    if (currentPage !== 1) {
      setCurrentPage(1);
    }
  }, [searchQuery, sortBy, sortOrder, currentPage]);

  // Handle search on Enter key press
  const handleSearchKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      setSearchQuery(searchTerm);
    }
  };

  // Handle search button click
  const handleSearchClick = () => {
    setSearchQuery(searchTerm);
  };

  // Get customer data with order statistics
  const customersWithStats = customers;

  // Filter and sort customers (handled by backend)
  const filteredCustomers = customers;

  // Pagination
  const totalPages = Math.ceil(totalCustomers / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const paginatedCustomers = filteredCustomers.slice(0, itemsPerPage);

  // Statistics
  const activeCustomers = customers.filter(c => c.status === 'active').length;
  const totalRevenue = customers.reduce((sum, customer) => sum + (Number(customer.totalSpent) || 0), 0);
  const avgOrderValue = totalRevenue / (activeCustomers || 1);

  const handleViewCustomer = (customer: any) => {
    setSelectedCustomer(customer);
    setShowCustomerModal(true);
  };

  const handleCloseModal = () => {
    setShowCustomerModal(false);
    setSelectedCustomer(null);
  };

  const handleSendEmail = (customerEmail: string) => {
    dispatch(addToast({
      type: 'info',
      title: 'Email Feature',
      message: `Email functionality for ${customerEmail} would open here in a real application.`,
    }));
  };

  const formatCurrency = (amount: number | undefined | null) => {
    return formatPrice(amount);
  };

  const getCustomerSegment = (customer: any) => {
    const totalSpent = customer.totalSpent || 0;
    const orderCount = customer.totalOrders || customer.orderCount || 0;
    
    if (totalSpent > 1000) return { label: 'VIP', color: 'status-success' };
    if (totalSpent > 500) return { label: 'Premium', color: 'status-info' };
    if (orderCount > 0) return { label: 'Active', color: 'status-warning' };
    return { label: 'New', color: 'bg-border-secondary text-text-muted' };
  };

  if (loadingCustomers) {
    return (
      <div className="flex justify-center items-center h-64">
        <LoadingSpinner size="lg" message="Loading customers..." />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Premium Header */}
      <Card variant="glass" className="animate-fade-in-up">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex items-center space-x-4">
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                Customer Management
              </h1>
              <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                <span>Total: {totalCustomers} customers</span>
                <span>•</span>
                <span className="text-green-400">Active: {activeCustomers}</span>
                <span>•</span>
                <span className="text-[var(--accent-electric)]">LTV: {formatCurrency(avgOrderValue)}</span>
              </div>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            <Button
              variant="secondary"
              icon={
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              }
            >
              Export Customers
            </Button>
          </div>
        </div>
      </Card>

      {/* Premium Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300">
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Total Customers</p>
              <p className="text-2xl font-bold text-[var(--text-primary)]">{totalCustomers}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-green-400 to-emerald-500 rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Active Customers</p>
              <p className="text-2xl font-bold text-green-400">{activeCustomers}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.2s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-orange)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Customer LTV</p>
              <p className="text-2xl font-bold text-[var(--accent-electric)]">{formatCurrency(totalRevenue / activeCustomers || 0)}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.3s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Avg Order Value</p>
              <p className="text-2xl font-bold text-[var(--accent-purple)]">{formatCurrency(avgOrderValue)}</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Filters and Search */}
      <div className="card-modern p-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Search */}
          <div className="relative">
            <input
              type="text"
              placeholder="Search customers... (Press Enter to search)"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyPress={handleSearchKeyPress}
              className="input-modern w-full pl-11 pr-12"
            />
            <button
              onClick={handleSearchClick}
              className="absolute right-2 top-1/2 transform -translate-y-1/2 p-1.5 rounded-lg bg-[var(--accent-electric)] text-white hover:bg-[var(--accent-electric)]/80 transition-all duration-200"
              title="Search"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </button>
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg className="w-5 h-5 text-text-muted" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
          </div>

          {/* Sort By */}
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="input-modern"
          >
            <option value="createdAt">Registration Date</option>
            <option value="firstName">First Name</option>
            <option value="lastName">Last Name</option>
            <option value="totalSpent">Total Spent</option>
            <option value="orderCount">Order Count</option>
            <option value="lastOrderDate">Last Order</option>
          </select>

          {/* Sort Order */}
          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value as 'asc' | 'desc')}
            className="input-modern"
          >
            <option value="desc">Descending</option>
            <option value="asc">Ascending</option>
          </select>
        </div>

        {/* Summary */}
        <div className="mt-4 flex items-center justify-between text-sm text-text-muted">
          <span>
            Showing {startIndex + 1}-{Math.min(startIndex + itemsPerPage, filteredCustomers.length)} of {filteredCustomers.length} customers
          </span>
          <span>
            {formatCurrency(filteredCustomers.reduce((sum, customer) => sum + customer.totalSpent, 0))} total value
          </span>
        </div>
      </div>

      {/* Customers Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {paginatedCustomers.map((customer, index) => {
          const segment = getCustomerSegment(customer);
          return (
            <div key={customer.id} className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
              {/* Customer Avatar */}
              <div className="flex items-center space-x-4 mb-4">
                <div className="w-12 h-12 bg-gradient-to-br from-accent-electric to-accent-purple rounded-full flex items-center justify-center">
                  <span className="text-white font-semibold text-lg">
                    {customer.firstName?.charAt(0) || 'U'}{customer.lastName?.charAt(0) || 'U'}
                  </span>
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-text-primary">
                    {customer.firstName || 'Unknown'} {customer.lastName || 'User'}
                  </h3>
                  <p className="text-sm text-text-muted">{customer.email}</p>
                </div>
              </div>

              {/* Customer Stats */}
              <div className="space-y-3 mb-4">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-text-muted">Segment:</span>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${segment.color}`}>
                    {segment.label}
                  </span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm text-text-muted">Orders:</span>
                  <span className="text-sm font-medium text-text-primary">{customer.totalOrders || customer.orderCount || 0}</span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm text-text-muted">Total Spent:</span>
                  <span className="text-sm font-medium text-accent-electric">
                    {formatCurrency(customer.totalSpent)}
                  </span>
                </div>
                
                {customer.lastOrderDate && (
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-text-muted">Last Order:</span>
                    <span className="text-sm text-text-primary">
                      {customer.lastOrderDate.toLocaleDateString()}
                    </span>
                  </div>
                )}
                
                <div className="flex justify-between items-center">
                  <span className="text-sm text-text-muted">Avg Order:</span>
                  <span className="text-sm text-text-primary">
                    {formatCurrency(customer.avgOrderValue)}
                  </span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => handleViewCustomer(customer)}
                  className="flex-1 btn-secondary text-xs py-2"
                >
                  <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                  View
                </button>
                <button
                  onClick={() => handleSendEmail(customer.email)}
                  className="px-3 py-2 bg-accent-electric hover:bg-accent-purple text-white rounded-lg transition-colors text-xs"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                  </svg>
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center space-x-2">
          <button
            onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
            disabled={currentPage === 1}
            className="btn-secondary px-4 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          
          {[...Array(Math.min(totalPages, 5))].map((_, i) => {
            const pageNum = currentPage <= 3 ? i + 1 : currentPage - 2 + i;
            if (pageNum > totalPages) return null;
            
            return (
              <button
                key={pageNum}
                onClick={() => setCurrentPage(pageNum)}
                className={`px-4 py-2 rounded-lg transition-all ${
                  currentPage === pageNum
                    ? 'btn-primary'
                    : 'btn-secondary'
                }`}
              >
                {pageNum}
              </button>
            );
          })}
          
          <button
            onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
            disabled={currentPage === totalPages}
            className="btn-secondary px-4 py-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </div>
      )}

      {/* Customer Details Modal */}
      {showCustomerModal && selectedCustomer && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
          <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-2xl p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto backdrop-blur-xl">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-headline text-text-primary">
                Customer Details
              </h2>
              <button
                onClick={handleCloseModal}
                className="text-text-muted hover:text-text-primary transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Customer Information */}
              <div className="space-y-6">
                <div className="flex items-center space-x-4">
                  <div className="w-16 h-16 bg-gradient-to-br from-accent-electric to-accent-purple rounded-full flex items-center justify-center">
                    <span className="text-white font-bold text-xl">
                      {selectedCustomer.firstName.charAt(0)}{selectedCustomer.lastName.charAt(0)}
                    </span>
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-text-primary">
                      {selectedCustomer.firstName} {selectedCustomer.lastName}
                    </h3>
                    <p className="text-text-muted">{selectedCustomer.email}</p>
                    <span className={`inline-block px-3 py-1 text-xs font-medium rounded-full mt-2 ${getCustomerSegment(selectedCustomer).color}`}>
                      {getCustomerSegment(selectedCustomer).label} Customer
                    </span>
                  </div>
                </div>

                <div className="space-y-4">
                  <h4 className="text-lg font-semibold text-text-primary">Customer Stats</h4>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-bg-glass p-4 rounded-lg">
                      <p className="text-sm text-text-muted">Total Orders</p>
                      <p className="text-2xl font-bold text-text-primary">{selectedCustomer.orderCount}</p>
                    </div>
                    <div className="bg-bg-glass p-4 rounded-lg">
                      <p className="text-sm text-text-muted">Total Spent</p>
                      <p className="text-2xl font-bold text-accent-electric">{formatCurrency(selectedCustomer.totalSpent)}</p>
                    </div>
                    <div className="bg-bg-glass p-4 rounded-lg">
                      <p className="text-sm text-text-muted">Avg Order Value</p>
                      <p className="text-2xl font-bold text-text-primary">{formatCurrency(selectedCustomer.avgOrderValue)}</p>
                    </div>
                    <div className="bg-bg-glass p-4 rounded-lg">
                      <p className="text-sm text-text-muted">Member Since</p>
                      <p className="text-sm font-medium text-text-primary">
                        {new Date(selectedCustomer.createdAt).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Customer Info */}
                <div>
                  <h4 className="text-lg font-semibold text-text-primary mb-4">Contact Information</h4>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-text-muted">Email:</span>
                      <span className="text-text-primary">{selectedCustomer.email}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-text-muted">Phone:</span>
                      <span className="text-text-primary">{selectedCustomer.phone || 'Not provided'}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-text-muted">Role:</span>
                      <span className="text-text-primary capitalize">{selectedCustomer.role}</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Order History */}
              <div>
                <h4 className="text-lg font-semibold text-text-primary mb-4">Recent Orders</h4>
                <div className="space-y-3 max-h-96 overflow-y-auto">
                  {selectedCustomer.orders.slice(0, 10).map((order: any) => (
                    <div key={order.id} className="bg-bg-glass p-4 rounded-lg">
                      <div className="flex justify-between items-start mb-2">
                        <span className="text-sm font-medium text-accent-electric">#{order.id}</span>
                        <span className="text-sm text-text-muted">
                          {new Date(order.createdAt).toLocaleDateString()}
                        </span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-text-muted">
                          {order.items.length} item{order.items.length !== 1 ? 's' : ''}
                        </span>
                        <span className="text-sm font-medium text-text-primary">
                          {formatCurrency(order.total)}
                        </span>
                      </div>
                      <div className="mt-2">
                        <span className={`inline-block px-2 py-1 text-xs font-medium rounded-full ${
                          order.status === 'delivered' ? 'status-success' :
                          order.status === 'processing' ? 'status-info' :
                          order.status === 'shipped' ? 'status-warning' :
                          'status-error'
                        }`}>
                          {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                        </span>
                      </div>
                    </div>
                  ))}
                  
                  {selectedCustomer.orders.length === 0 && (
                    <div className="text-center py-8 text-text-muted">
                      <svg className="w-12 h-12 mx-auto mb-4 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                      </svg>
                      <p>No orders yet</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center justify-end space-x-4 mt-8 pt-6 border-t border-border-primary">
              <button
                onClick={handleCloseModal}
                className="btn-secondary px-6 py-2"
              >
                Close
              </button>
              <button
                onClick={() => handleSendEmail(selectedCustomer.email)}
                className="btn-primary px-6 py-2"
              >
                <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
                Send Email
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminCustomers;