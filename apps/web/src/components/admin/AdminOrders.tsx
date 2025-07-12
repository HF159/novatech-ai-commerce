import React, { useState, useEffect, useCallback } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { Card, Button, Input, LoadingSpinner } from '../shared';
import { formatPrice } from '../../utils';
import { adminService } from '../../services/adminService';

type OrderStatus = 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';

const AdminOrders: React.FC = () => {
  const dispatch = useAppDispatch();
  
  const [orders, setOrders] = useState<any[]>([]);
  const [totalOrders, setTotalOrders] = useState(0);
  const [loadingOrders, setLoadingOrders] = useState(false);
  const [isInitialLoad, setIsInitialLoad] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [searchQuery, setSearchQuery] = useState(''); // This will be used for API calls
  const [statusFilter, setStatusFilter] = useState<OrderStatus | ''>('');
  const [sortBy, setSortBy] = useState('createdAt');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(10);
  const [selectedOrder, setSelectedOrder] = useState<any | null>(null);
  const [showOrderModal, setShowOrderModal] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const fetchAdminOrders = useCallback(async () => {
    setLoadingOrders(true);
    try {
      const response = await adminService.getOrders({
        page: currentPage,
        limit: itemsPerPage,
        search: searchQuery,
        status: statusFilter || undefined
      });
      setOrders(response.orders);
      setTotalOrders(response.total);
    } catch (error) {
      console.error('Failed to fetch admin orders:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to load orders. Please try again.',
      }));
    } finally {
      setLoadingOrders(false);
      setIsInitialLoad(false);
    }
  }, [currentPage, searchQuery, statusFilter, sortBy, sortOrder, itemsPerPage, dispatch]);

  useEffect(() => {
    fetchAdminOrders();
  }, [fetchAdminOrders]);

  // Reset to page 1 when filters change
  useEffect(() => {
    if (currentPage !== 1) {
      setCurrentPage(1);
    }
  }, [searchQuery, statusFilter, sortBy, sortOrder, currentPage]);

  // Filter and sort orders (handled by backend)
  const filteredOrders = orders || [];

  // Pagination
  const totalPages = Math.ceil(totalOrders / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const paginatedOrders = filteredOrders.slice(0, itemsPerPage);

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

  // Statistics
  const pendingOrders = (orders || []).filter(o => o?.status === 'pending').length;
  const processingOrders = (orders || []).filter(o => o?.status === 'processing').length;
  const shippedOrders = (orders || []).filter(o => o?.status === 'shipped').length;
  const deliveredOrders = (orders || []).filter(o => o?.status === 'delivered').length;
  const totalRevenue = (orders || []).reduce((sum, order) => sum + (Number(order?.total) || 0), 0);

  const handleStatusUpdate = async (orderId: string, newStatus: OrderStatus) => {
    setIsLoading(true);
    try {
      await adminService.updateOrderStatus(orderId, newStatus);
      
      dispatch(addToast({
        type: 'success',
        title: 'Order Updated',
        message: `Order #${orderId} status updated to ${newStatus}.`,
      }));
      
      // Update the selected order if it's currently open
      if (selectedOrder && selectedOrder.id === orderId) {
        setSelectedOrder({ ...selectedOrder, status: newStatus });
      }
      
      // Refresh orders list
      fetchAdminOrders();
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update order status. Please try again.',
      }));
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewOrder = (order: any) => {
    setSelectedOrder(order);
    setShowOrderModal(true);
  };

  const handleCloseModal = () => {
    setShowOrderModal(false);
    setSelectedOrder(null);
  };


  const formatCurrency = (amount: number) => {
    return formatPrice(amount);
  };

  // Show loading skeleton only for initial load
  if (isInitialLoad) {
    return (
      <div className="space-y-8 animate-pulse">
        <div className="h-32 bg-white/10 rounded-2xl"></div>
        <div className="h-20 bg-white/10 rounded-2xl"></div>
        <div className="h-96 bg-white/10 rounded-2xl"></div>
        <div className="flex justify-center">
          <LoadingSpinner size="lg" message="Loading orders..." />
        </div>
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
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                Orders Management
              </h1>
              <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                <span>Total Orders: {totalOrders}</span>
                <span>•</span>
                <span className="text-orange-400">Pending: {pendingOrders}</span>
                <span>•</span>
                <span className="text-green-400">Delivered: {deliveredOrders}</span>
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
              Export Orders
            </Button>
          </div>
        </div>
      </Card>

      {/* Premium Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300">
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Total Orders</p>
              <p className="text-xl font-bold text-[var(--text-primary)]">{totalOrders}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.1s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-orange-400 to-red-500 rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Pending</p>
              <p className="text-xl font-bold text-orange-400">{pendingOrders}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.2s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Processing</p>
              <p className="text-xl font-bold text-blue-400">{processingOrders}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.3s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Shipped</p>
              <p className="text-xl font-bold text-[var(--accent-purple)]">{shippedOrders}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.4s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-green-400 to-emerald-500 rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Delivered</p>
              <p className="text-xl font-bold text-green-400">{deliveredOrders}</p>
            </div>
          </div>
        </Card>

        <Card variant="glass" className="animate-fade-in-up hover:scale-105 transition-all duration-300" style={{animationDelay: '0.5s'}}>
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-orange)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <div>
              <p className="text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wide">Revenue</p>
              <p className="text-xl font-bold text-[var(--accent-electric)]">{formatCurrency(totalRevenue)}</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Advanced Filters */}
      <Card variant="glass" className="animate-fade-in-up" style={{animationDelay: '0.6s'}}>
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold text-[var(--text-primary)] flex items-center space-x-3">
            <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-xl flex items-center justify-center">
              <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
              </svg>
            </div>
            <span>Advanced Filters</span>
          </h3>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => {
              setSearchTerm('');
              setStatusFilter('');
              setSortBy('createdAt');
              setSortOrder('desc');
            }}
            icon={
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            }
          >
            Clear All
          </Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <div className="relative">
            <Input
              type="text"
              placeholder="Search by order ID, email, or name... (Press Enter to search)"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyPress={handleSearchKeyPress}
              leftIcon={
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              }
              fullWidth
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
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as OrderStatus | '')}
            className="input-modern"
          >
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="processing">Processing</option>
            <option value="shipped">Shipped</option>
            <option value="delivered">Delivered</option>
            <option value="cancelled">Cancelled</option>
          </select>

          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="input-modern"
          >
            <option value="createdAt">Sort by Date</option>
            <option value="total">Sort by Total</option>
            <option value="status">Sort by Status</option>
          </select>

          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value as 'asc' | 'desc')}
            className="input-modern"
          >
            <option value="desc">Newest First ↓</option>
            <option value="asc">Oldest First ↑</option>
          </select>
        </div>

        {/* Results Summary */}
        <div className="flex items-center justify-between pt-4 border-t border-white/10">
          <div className="flex items-center space-x-6 text-sm">
            <span className="text-[var(--text-primary)] font-medium">
              {filteredOrders.length} of {orders.length} orders
            </span>
            <span className="text-orange-400 font-medium">
              {orders.filter(o => o.status === 'pending').length} pending
            </span>
            <span className="text-green-400 font-medium">
              {orders.filter(o => o.status === 'delivered').length} delivered
            </span>
          </div>
          <div className="flex items-center space-x-4 text-sm">
            <span className="text-[var(--text-secondary)]">
              Page {currentPage} of {totalPages}
            </span>
            <span className="text-[var(--accent-electric)] font-bold">
              {formatCurrency(filteredOrders.reduce((sum, order) => sum + order.total, 0))} total
            </span>
          </div>
        </div>
      </Card>

      {/* Premium Orders Table */}
      <Card variant="glass" className="overflow-hidden animate-fade-in-up" style={{animationDelay: '0.7s'}}>
        {/* Non-blocking loading indicator */}
        {loadingOrders && (
          <div className="flex items-center justify-center space-x-2 py-3 border-b border-white/10">
            <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
            <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
            <span className="text-sm text-[var(--text-secondary)] font-medium">Updating orders...</span>
          </div>
        )}
        <div className={`overflow-x-auto transition-opacity duration-300 ${loadingOrders ? 'opacity-50' : 'opacity-100'}`}>
          <table className="w-full">
            <thead>
              <tr className="border-b border-white/10">
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Order ID</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Customer</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Date</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Status</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Items</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Total</th>
                <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Actions</th>
              </tr>
            </thead>
            <tbody>
              {paginatedOrders.map((order, index) => (
                <tr 
                  key={order.id} 
                  className="border-b border-white/5 hover:bg-white/5 transition-all duration-300 animate-fade-in-up group"
                  style={{animationDelay: `${index * 0.05}s`}}
                >
                  <td className="py-4 px-6">
                    <span className="text-sm font-mono font-medium text-[var(--accent-electric)] group-hover:text-[var(--accent-purple)] transition-colors">
                      #{String(order.id).slice(-8)}
                    </span>
                  </td>
                  <td className="py-4 px-6">
                    <div className="space-y-1">
                      <p className="text-sm font-medium text-[var(--text-primary)] group-hover:text-[var(--accent-electric)] transition-colors">
                        {(order.shippingAddress as any)?.name || 
                         `${(order.shippingAddress as any)?.firstName || ''} ${(order.shippingAddress as any)?.lastName || ''}`.trim() ||
                         order.customerName || 'N/A'}
                      </p>
                      <p className="text-xs text-[var(--text-secondary)]">{(order.shippingAddress as any)?.email || (order as any).customerEmail || order.customerEmail || 'N/A'}</p>
                      {(order.shippingAddress as any)?.phone && (
                        <p className="text-xs text-[var(--text-secondary)] flex items-center space-x-1">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                          </svg>
                          <span>{(order.shippingAddress as any).phone}</span>
                        </p>
                      )}
                    </div>
                  </td>
                  <td className="py-4 px-6">
                    <div className="space-y-1">
                      <span className="text-sm text-[var(--text-primary)]">
                        {new Date(order.createdAt).toLocaleDateString()}
                      </span>
                      <p className="text-xs text-[var(--text-secondary)]">
                        {new Date(order.createdAt).toLocaleTimeString()}
                      </p>
                    </div>
                  </td>
                  <td className="py-4 px-6">
                    <select
                      value={order.status}
                      onChange={(e) => handleStatusUpdate(order.id, e.target.value as OrderStatus)}
                      disabled={isLoading}
                      className={`text-xs font-bold px-3 py-2 rounded-xl border-0 outline-none transition-all cursor-pointer hover:shadow-lg hover:scale-105 ${
                        isLoading ? 'opacity-50 cursor-not-allowed' : ''
                      }`}
                      style={{
                        backgroundColor: order.status === 'delivered' ? '#10b981' :
                                       order.status === 'processing' ? '#3b82f6' :
                                       order.status === 'shipped' ? '#f59e0b' :
                                       order.status === 'pending' ? '#ef4444' : '#6b7280',
                        color: 'white'
                      }}
                    >
                      <option value="pending">Pending</option>
                      <option value="processing">Processing</option>
                      <option value="shipped">Shipped</option>
                      <option value="delivered">Delivered</option>
                      <option value="cancelled">Cancelled</option>
                    </select>
                  </td>
                  <td className="py-4 px-6">
                    <div className="flex items-center space-x-2">
                      <span className="text-sm text-[var(--text-primary)]">
                        {order.items?.length || 0}
                      </span>
                      <span className="text-xs text-[var(--text-secondary)]">
                        item{(order.items?.length || 0) !== 1 ? 's' : ''}
                      </span>
                    </div>
                  </td>
                  <td className="py-4 px-6">
                    <span className="text-sm font-bold text-[var(--accent-electric)] bg-[var(--accent-electric)]/10 px-3 py-2 rounded-xl border border-[var(--accent-electric)]/30">
                      {formatCurrency(order.total)}
                    </span>
                  </td>
                  <td className="py-4 px-6">
                    <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={() => handleViewOrder(order)}
                        icon={
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                          </svg>
                        }
                      >
                        View Details
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Premium Pagination */}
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
          
          {[...Array(totalPages)].map((_, i) => (
            <button
              key={i + 1}
              onClick={() => setCurrentPage(i + 1)}
              className={`px-4 py-2 rounded-lg transition-all ${
                currentPage === i + 1
                  ? 'btn-primary'
                  : 'btn-secondary'
              }`}
            >
              {i + 1}
            </button>
          ))}
          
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

      {/* Premium Order Details Modal */}
      {showOrderModal && selectedOrder && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-3xl p-8 max-w-5xl w-full max-h-[90vh] overflow-y-auto shadow-2xl backdrop-blur-xl">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center space-x-4">
                <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
                  <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gradient">
                    Order Details
                  </h2>
                  <p className="text-[var(--text-secondary)] font-mono">#{String(selectedOrder.id).slice(-8)}</p>
                </div>
              </div>
              <button
                onClick={handleCloseModal}
                className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors p-2 hover:bg-white/10 rounded-xl"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Order Information */}
              <div className="space-y-6">
                <Card variant="glass">
                  <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
                    <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center">
                      <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    </div>
                    <span>Order Information</span>
                  </h3>
                  <div className="space-y-4">
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Order Date:</span>
                      <span className="text-[var(--text-primary)] font-medium">{new Date(selectedOrder.createdAt).toLocaleDateString()}</span>
                    </div>
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Status:</span>
                      <span className={`px-3 py-1 text-xs font-bold rounded-xl ${
                        selectedOrder.status === 'delivered' ? 'bg-green-500 text-white' :
                        selectedOrder.status === 'processing' ? 'bg-blue-500 text-white' :
                        selectedOrder.status === 'shipped' ? 'bg-yellow-500 text-white' :
                        selectedOrder.status === 'pending' ? 'bg-red-500 text-white' : 'bg-gray-500 text-white'
                      }`}>
                        {selectedOrder.status.charAt(0).toUpperCase() + selectedOrder.status.slice(1)}
                      </span>
                    </div>
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Customer Email:</span>
                      <span className="text-[var(--text-primary)] font-medium">{(selectedOrder.shippingAddress as any)?.email || (selectedOrder as any).customerEmail || selectedOrder.customerEmail || 'N/A'}</span>
                    </div>
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Phone Number:</span>
                      <span className="text-[var(--text-primary)] font-medium">{(selectedOrder.shippingAddress as any)?.phone || 'N/A'}</span>
                    </div>
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Payment Method:</span>
                      <span className="text-[var(--text-primary)] font-medium flex items-center space-x-2">
                        <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                        </svg>
                        <span>Cash on Delivery</span>
                      </span>
                    </div>
                    <div className="flex justify-between items-center p-3 glass rounded-xl">
                      <span className="text-[var(--text-secondary)]">Total Amount:</span>
                      <span className="text-[var(--accent-electric)] font-bold text-lg">{formatCurrency(selectedOrder.total)}</span>
                    </div>
                  </div>
                </Card>

                {/* Shipping Address */}
                {selectedOrder.shippingAddress && (
                  <Card variant="glass">
                    <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
                      <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-lg flex items-center justify-center">
                        <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                        </svg>
                      </div>
                      <span>Shipping Address</span>
                    </h3>
                    <div className="glass p-4 rounded-xl space-y-2">
                      <p className="text-[var(--text-primary)] font-medium">
                        {(selectedOrder.shippingAddress as any).name || 
                         `${(selectedOrder.shippingAddress as any).firstName || ''} ${(selectedOrder.shippingAddress as any).lastName || ''}`.trim() ||
                         'No Name Provided'}
                      </p>
                      <p className="text-[var(--text-secondary)]">
                        {(selectedOrder.shippingAddress as any).address_line_1 || (selectedOrder.shippingAddress as any).address || 'No Address Provided'}
                      </p>
                      {(selectedOrder.shippingAddress as any).address_line_2 && (
                        <p className="text-[var(--text-secondary)]">
                          {(selectedOrder.shippingAddress as any).address_line_2}
                        </p>
                      )}
                      <p className="text-[var(--text-secondary)]">
                        {(selectedOrder.shippingAddress as any).city || 'No City'}, {(selectedOrder.shippingAddress as any).state || 'No State'} {(selectedOrder.shippingAddress as any).postal_code || (selectedOrder.shippingAddress as any).zipCode || ''}
                      </p>
                      <p className="text-[var(--text-secondary)]">{(selectedOrder.shippingAddress as any).country || 'No Country'}</p>
                      {(selectedOrder.shippingAddress as any).phone && (
                        <p className="text-[var(--text-secondary)] flex items-center space-x-2">
                          <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                          </svg>
                          <span>{(selectedOrder.shippingAddress as any).phone}</span>
                        </p>
                      )}
                      {(selectedOrder.shippingAddress as any).email && (
                        <p className="text-[var(--text-secondary)] flex items-center space-x-2">
                          <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                          </svg>
                          <span>{(selectedOrder.shippingAddress as any).email}</span>
                        </p>
                      )}
                    </div>
                  </Card>
                )}
              </div>

              {/* Order Items */}
              <Card variant="glass">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-[var(--text-primary)] flex items-center space-x-2">
                    <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-orange)] to-[var(--accent-pink)] rounded-lg flex items-center justify-center">
                      <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                      </svg>
                    </div>
                    <span>Order Items ({(selectedOrder.items || []).length})</span>
                  </h3>
                  <span className="text-sm text-[var(--text-secondary)] bg-[var(--accent-electric)]/10 px-3 py-1 rounded-lg border border-[var(--accent-electric)]/30">
                    {(selectedOrder.items || []).reduce((sum: number, item: any) => sum + (item.quantity || 0), 0)} total units
                  </span>
                </div>
                <div className="space-y-4">
                  {(selectedOrder.items || []).map((item: any, index: number) => (
                    <div key={index} className="p-6 glass rounded-2xl hover:bg-white/10 transition-all duration-300 group border border-white/10">
                      <div className="flex items-start space-x-6">
                        {/* Product Image */}
                        <div className="w-20 h-20 rounded-xl overflow-hidden bg-white/10 flex-shrink-0 border border-white/20">
                          <img
                            src={item.productImage || item.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=80&h=80&fit=crop'}
                            alt={item.product_name || item.productName || item.name || 'Product'}
                            className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                            onError={(e) => {
                              (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=80&h=80&fit=crop';
                            }}
                          />
                        </div>
                        
                        {/* Product Details */}
                        <div className="flex-1 min-w-0">
                          <div className="flex items-start justify-between mb-3">
                            <div className="flex-1">
                              <h4 className="font-bold text-[var(--text-primary)] text-base mb-1 group-hover:text-[var(--accent-electric)] transition-colors">
                                {item.product_name || item.productName || item.name || 'Unknown Product'}
                              </h4>
                              {item.description && (
                                <p className="text-sm text-[var(--text-secondary)] line-clamp-2 mb-2">
                                  {item.description}
                                </p>
                              )}
                            </div>
                            <div className="text-right flex-shrink-0 ml-4">
                              <p className="font-bold text-[var(--accent-electric)] text-lg">
                                {formatCurrency(item.subtotal || item.total || ((item.price || 0) * (item.quantity || 0)))}
                              </p>
                              <p className="text-xs text-[var(--text-secondary)] mt-1">
                                {formatCurrency(item.price || 0)} × {item.quantity || 0}
                              </p>
                            </div>
                          </div>
                          
                          {/* Product Information Grid */}
                          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-4">
                            {item.sku && (
                              <div className="flex items-center space-x-2">
                                <div className="w-2 h-2 bg-[var(--accent-electric)] rounded-full"></div>
                                <div>
                                  <p className="text-xs text-[var(--text-secondary)] uppercase tracking-wide">SKU</p>
                                  <p className="text-sm font-medium text-[var(--text-primary)] font-mono">{item.sku}</p>
                                </div>
                              </div>
                            )}
                            
                            {item.brand && item.brand !== 'Unknown Brand' && (
                              <div className="flex items-center space-x-2">
                                <div className="w-2 h-2 bg-[var(--accent-purple)] rounded-full"></div>
                                <div>
                                  <p className="text-xs text-[var(--text-secondary)] uppercase tracking-wide">Brand</p>
                                  <p className="text-sm font-medium text-[var(--text-primary)]">{item.brand}</p>
                                </div>
                              </div>
                            )}
                            
                            {item.category && (
                              <div className="flex items-center space-x-2">
                                <div className="w-2 h-2 bg-[var(--accent-orange)] rounded-full"></div>
                                <div>
                                  <p className="text-xs text-[var(--text-secondary)] uppercase tracking-wide">Category</p>
                                  <p className="text-sm font-medium text-[var(--text-primary)]">{item.category}</p>
                                </div>
                              </div>
                            )}
                            
                            <div className="flex items-center space-x-2">
                              <div className="w-2 h-2 bg-[var(--accent-neon)] rounded-full"></div>
                              <div>
                                <p className="text-xs text-[var(--text-secondary)] uppercase tracking-wide">Stock</p>
                                <p className={`text-sm font-medium ${
                                  (item.stock_quantity || 0) > 10 ? 'text-green-400' : 
                                  (item.stock_quantity || 0) > 0 ? 'text-yellow-400' : 'text-red-400'
                                }`}>
                                  {item.stock_quantity || 0} units
                                </p>
                              </div>
                            </div>
                          </div>
                          
                          {/* Price Comparison & Status */}
                          <div className="flex items-center justify-between pt-3 border-t border-white/10">
                            <div className="flex items-center space-x-4">
                              {/* Quantity Badge */}
                              <span className="px-4 py-2 bg-[var(--accent-electric)]/20 text-[var(--accent-electric)] rounded-xl font-bold text-sm border border-[var(--accent-electric)]/30">
                                Qty: {item.quantity || 0}
                              </span>
                              
                              {/* Price at Order Time */}
                              <div className="flex items-center space-x-2">
                                <span className="text-xs text-[var(--text-secondary)]">Order Price:</span>
                                <span className="font-semibold text-[var(--text-primary)]">
                                  {formatCurrency(item.price || 0)}
                                </span>
                              </div>
                              
                              {/* Current vs Order Price Comparison */}
                              {item.original_price && item.original_price !== item.price && (
                                <div className="flex items-center space-x-2">
                                  <span className="text-xs text-[var(--text-secondary)]">Current:</span>
                                  <span className={`font-semibold ${
                                    item.original_price > item.price ? 'text-red-400' : 'text-green-400'
                                  }`}>
                                    {formatCurrency(item.original_price)}
                                  </span>
                                  {item.sale_price && (
                                    <span className="text-xs px-2 py-1 bg-red-500/20 text-red-400 rounded-md font-medium">
                                      ON SALE
                                    </span>
                                  )}
                                </div>
                              )}
                            </div>
                            
                            {/* Product Status */}
                            <div className="flex items-center space-x-2">
                              <span className={`px-3 py-1 text-xs font-bold rounded-xl ${
                                item.is_active ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'
                              }`}>
                                {item.is_active ? 'Active' : 'Inactive'}
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Order Summary */}
                <div className="mt-6 p-6 bg-gradient-to-br from-[var(--accent-electric)]/10 to-[var(--accent-purple)]/10 rounded-2xl border border-[var(--accent-electric)]/30">
                  <div className="space-y-3 text-sm">
                    <div className="flex justify-between text-[var(--text-primary)] font-medium">
                      <span>Subtotal:</span>
                      <span className="text-[var(--accent-electric)]">{formatCurrency(selectedOrder.subtotal || 0)}</span>
                    </div>
                    <div className="flex justify-between text-[var(--text-primary)] font-medium">
                      <span>Tax:</span>
                      <span className="text-[var(--accent-electric)]">{formatCurrency(selectedOrder.tax || 0)}</span>
                    </div>
                    <div className="flex justify-between text-[var(--text-primary)] font-medium">
                      <span>Shipping:</span>
                      <span className="text-[var(--accent-electric)]">{formatCurrency(selectedOrder.shipping || 0)}</span>
                    </div>
                    <div className="border-t border-[var(--accent-electric)]/30 pt-3 mt-3">
                      <div className="flex justify-between text-[var(--text-primary)] font-bold text-lg">
                        <span>Total:</span>
                        <span className="text-[var(--accent-electric)] text-xl">{formatCurrency(selectedOrder.total)}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </Card>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center justify-end space-x-4 mt-8 pt-6 border-t border-white/10">
              <Button
                variant="secondary"
                onClick={handleCloseModal}
              >
                Close
              </Button>
              <Button
                variant="primary"
                icon={
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H9.5a2 2 0 01-2-2V7a2 2 0 00-2-2H3" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 21V3" />
                  </svg>
                }
              >
                Print Invoice
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminOrders;