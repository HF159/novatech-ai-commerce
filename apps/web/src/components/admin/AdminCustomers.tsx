import React, { useState, useEffect, useCallback } from 'react';
import { useAppDispatch } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { Card, Button, LoadingSpinner } from '../shared';
import { formatPrice } from '../../utils';
import { adminService } from '../../services/adminService';

interface CustomerFormData {
  name: string;
  email: string;
  phone: string;
  password: string;
}

const AdminCustomers: React.FC = () => {
  const dispatch = useAppDispatch();
  
  const [customers, setCustomers] = useState<any[]>([]);
  const [totalCustomers, setTotalCustomers] = useState(0);
  const [loadingCustomers, setLoadingCustomers] = useState(false);
  const [isInitialLoad, setIsInitialLoad] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [searchQuery, setSearchQuery] = useState(''); // This will be used for API calls
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'inactive'>('all');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(12);
  const [showForm, setShowForm] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState<any | null>(null);
  const [formData, setFormData] = useState<CustomerFormData>({
    name: '',
    email: '',
    phone: '',
    password: '',
  });
  const [validationErrors, setValidationErrors] = useState<any>(null);
  const [showErrorModal, setShowErrorModal] = useState(false);

  const fetchAdminCustomers = useCallback(async () => {
    setLoadingCustomers(true);
    try {
      const response = await adminService.getCustomers({
        page: currentPage,
        limit: itemsPerPage,
        search: searchQuery,
        status: statusFilter,
        sortBy: sortBy,
        sortOrder: sortOrder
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
      setIsInitialLoad(false);
    }
  }, [currentPage, searchQuery, statusFilter, sortBy, sortOrder, itemsPerPage, dispatch]);

  useEffect(() => {
    fetchAdminCustomers();
  }, [fetchAdminCustomers]);

  // Reset to page 1 when filters change
  useEffect(() => {
    if (currentPage !== 1) {
      setCurrentPage(1);
    }
  }, [searchQuery, statusFilter, sortBy, sortOrder, currentPage]);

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
  const activeCustomers = customers.filter(c => c.email_verified_at).length;
  const totalRevenue = customers.reduce((sum, customer) => sum + (Number(customer.total_spent) || 0), 0);
  const avgOrderValue = totalRevenue / (activeCustomers || 1);


  const handleOpenForm = (customer?: any) => {
    if (customer) {
      setEditingCustomer(customer);
      setFormData({
        name: customer.name || '',
        email: customer.email || '',
        phone: customer.phone || '',
        password: '',
      });
    } else {
      setEditingCustomer(null);
      setFormData({
        name: '',
        email: '',
        phone: '',
        password: '',
      });
    }
    setShowForm(true);
  };

  const handleCloseForm = () => {
    setShowForm(false);
    setEditingCustomer(null);
    setValidationErrors(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      if (editingCustomer) {
        await adminService.updateCustomer(editingCustomer.id, formData);
        dispatch(addToast({
          type: 'success',
          title: 'Customer Updated',
          message: `${formData.name} has been updated successfully.`,
        }));
      } else {
        await adminService.createCustomer(formData);
        dispatch(addToast({
          type: 'success',
          title: 'Customer Created',
          message: `${formData.name} has been created successfully.`,
        }));
      }
      
      handleCloseForm();
      fetchAdminCustomers();
    } catch (error: any) {
      console.error('Customer save error:', error);
      
      let errorMessage = 'Failed to save customer. Please try again.';
      
      // Handle validation errors
      if (error.response?.data?.errors) {
        const errors = error.response.data.errors;
        setValidationErrors(errors);
        setShowErrorModal(true);
        errorMessage = `Validation failed. Click to see details.`;
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.status === 422) {
        errorMessage = 'Validation failed. Please check your input fields.';
      }
      
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: errorMessage,
      }));
    }
  };

  const handleDelete = async (customerId: string, customerName: string) => {
    if (window.confirm(`Are you sure you want to delete ${customerName}?`)) {
      try {
        console.log('🔄 Attempting to delete customer:', customerId, customerName);
        const response = await adminService.deleteCustomer(customerId);
        console.log('✅ Customer deletion response:', response);
        
        dispatch(addToast({
          type: 'success',
          title: response.action === 'deactivated' ? 'Customer Deactivated' : 'Customer Deleted',
          message: response.message || 'Customer has been deleted successfully.',
        }));
        fetchAdminCustomers();
      } catch (error: any) {
        console.error('❌ Failed to delete customer:', error);
        console.error('Error response:', error.response?.data);
        
        let errorMessage = 'Failed to delete customer. Please try again.';
        
        if (error.response?.status === 401) {
          errorMessage = 'You are not authorized to delete customers. Please login as admin.';
        } else if (error.response?.status === 403) {
          errorMessage = 'You do not have permission to delete customers.';
        } else if (error.response?.status === 404) {
          errorMessage = 'Customer not found. They may have already been deleted.';
        } else if (error.response?.status === 422) {
          errorMessage = error.response.data?.message || 'Cannot delete customer. They may have existing orders.';
        } else if (error.response?.data?.message) {
          errorMessage = error.response.data.message;
        } else if (error.message) {
          errorMessage = error.message;
        }
        
        dispatch(addToast({
          type: 'error',
          title: 'Delete Failed',
          message: errorMessage,
        }));
      }
    }
  };

  const handleToggleStatus = async (customerId: string, currentStatus: boolean) => {
    try {
      await adminService.updateCustomer(customerId, {
        email_verified_at: currentStatus ? null : new Date().toISOString()
      });
      dispatch(addToast({
        type: 'success',
        title: 'Status Updated',
        message: `Customer has been ${currentStatus ? 'deactivated' : 'activated'} successfully.`,
      }));
      fetchAdminCustomers();
    } catch (error) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to update customer status. Please try again.',
      }));
    }
  };


  const formatCurrency = (amount: number | undefined | null) => {
    return formatPrice(amount);
  };

  const getCustomerSegment = (customer: any) => {
    const totalSpent = customer.total_spent || 0;
    const orderCount = customer.orders_count || 0;
    
    if (totalSpent > 1000) return { label: 'VIP', color: 'status-success' };
    if (totalSpent > 500) return { label: 'Premium', color: 'bg-blue-900/20 text-blue-400 border border-blue-500/30' };
    if (orderCount > 0) return { label: 'Active', color: 'status-warning' };
    return { label: 'New', color: 'bg-gray-900/20 text-gray-400 border border-gray-500/30' };
  };

  const isCustomerActive = (customer: any) => {
    return customer.email_verified_at !== null;
  };

  // Show loading skeleton only for initial load
  if (isInitialLoad) {
    return (
      <div className="space-y-8 animate-pulse">
        <div className="h-32 bg-white/10 rounded-2xl"></div>
        <div className="h-20 bg-white/10 rounded-2xl"></div>
        <div className="h-96 bg-white/10 rounded-2xl"></div>
        <div className="flex justify-center">
          <LoadingSpinner size="lg" message="Loading customers..." />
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
            <Button
              variant="primary"
              onClick={() => handleOpenForm()}
              icon={
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              }
            >
              Add Customer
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

      {/* Advanced Filters */}
      <div className="card-modern p-6 animate-fade-in-up" style={{animationDelay: '0.1s'}}>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
              </svg>
            </div>
            <div>
              <h3 className="text-xl font-bold text-gradient">Advanced Filters</h3>
              <p className="text-sm text-gray-400">Search and filter your customers</p>
            </div>
          </div>
          <button
            onClick={() => {
              setSearchTerm('');
              setSearchQuery('');
              setStatusFilter('all');
              setSortBy('created_at');
              setSortOrder('desc');
            }}
            className="btn-secondary px-4 py-2 flex items-center space-x-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
            <span>Clear All</span>
          </button>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          {/* Search Input */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300">
              Search Customers
            </label>
            <div className="relative">
              <input
                type="text"
                placeholder="Search customers..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                onKeyPress={handleSearchKeyPress}
                className="input-modern pl-10 pr-12 w-full"
              />
              <div className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400">
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <button
                onClick={handleSearchClick}
                className="absolute right-2 top-1/2 transform -translate-y-1/2 p-1.5 rounded-lg bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white hover:scale-105 transition-all duration-200"
                title="Search"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </button>
            </div>
          </div>

          {/* Status Filter */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300">
              Status
            </label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value as 'all' | 'active' | 'inactive')}
              className="input-modern w-full"
            >
              <option value="all">📊 All Status</option>
              <option value="active">✅ Active</option>
              <option value="inactive">❌ Inactive</option>
            </select>
          </div>

          {/* Sort By */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300">
              Sort By
            </label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="input-modern w-full"
            >
              <option value="created_at">📅 Registration Date</option>
              <option value="name">📝 Name</option>
              <option value="total_spent">💰 Total Spent</option>
              <option value="orders_count">📦 Order Count</option>
            </select>
          </div>

          {/* Sort Order */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300">
              Sort Order
            </label>
            <select
              value={sortOrder}
              onChange={(e) => setSortOrder(e.target.value as 'asc' | 'desc')}
              className="input-modern w-full"
            >
              <option value="asc">⬆️ Ascending</option>
              <option value="desc">⬇️ Descending</option>
            </select>
          </div>
        </div>

        {/* Results Summary */}
        <div className="flex items-center justify-between pt-4 border-t border-white/10">
          <div className="flex items-center space-x-6 text-sm">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-blue-400 rounded-full"></div>
              <span className="text-white font-medium">
                {totalCustomers} Total Customers
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-green-400 font-medium">
                {activeCustomers} Active
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-[var(--accent-electric)] rounded-full"></div>
              <span className="text-[var(--accent-electric)] font-medium">
                {formatCurrency(totalRevenue)} Total Revenue
              </span>
            </div>
          </div>
          <div className="flex items-center space-x-2 text-sm text-gray-400">
            <span>Page {currentPage} of {totalPages}</span>
            {loadingCustomers && (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
                <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Customers Grid */}
      <div className="space-y-4">
        {/* Non-blocking loading indicator */}
        {loadingCustomers && (
          <div className="flex items-center justify-center space-x-2 py-3">
            <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
            <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
            <span className="text-sm text-[var(--text-secondary)] font-medium">Updating customers...</span>
          </div>
        )}
        <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 transition-opacity duration-300 ${loadingCustomers ? 'opacity-50' : 'opacity-100'}`}>
        {paginatedCustomers.map((customer, index) => {
          const segment = getCustomerSegment(customer);
          return (
            <div key={customer.id} className="card-modern p-6 hover:scale-105 transition-all duration-300 animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
              {/* Customer Avatar */}
              <div className="flex items-center space-x-4 mb-4">
                <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full flex items-center justify-center">
                  <span className="text-white font-semibold text-lg">
                    {customer.name ? customer.name.charAt(0).toUpperCase() : 'U'}
                    {customer.name && customer.name.split(' ').length > 1 ? customer.name.split(' ')[1].charAt(0).toUpperCase() : ''}
                  </span>
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-[var(--text-primary)]">
                    {customer.name || 'Unknown User'}
                  </h3>
                  <p className="text-sm text-[var(--text-secondary)]">{customer.email}</p>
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
                  <span className="text-sm text-[var(--text-secondary)]">Orders:</span>
                  <span className="text-sm font-medium text-[var(--text-primary)]">{customer.orders_count || 0}</span>
                </div>
                
                <div className="flex justify-between items-center">
                  <span className="text-sm text-[var(--text-secondary)]">Total Spent:</span>
                  <span className="text-sm font-medium text-[var(--accent-electric)]">
                    {formatCurrency(customer.total_spent || 0)}
                  </span>
                </div>
                
                {customer.last_order_date && (
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-[var(--text-secondary)]">Last Order:</span>
                    <span className="text-sm text-[var(--text-primary)]">
                      {new Date(customer.last_order_date).toLocaleDateString()}
                    </span>
                  </div>
                )}
                
                <div className="flex justify-between items-center">
                  <span className="text-sm text-[var(--text-secondary)]">Member Since:</span>
                  <span className="text-sm text-[var(--text-primary)]">
                    {customer.created_at ? new Date(customer.created_at).toLocaleDateString() : 'Unknown'}
                  </span>
                </div>
              </div>

              {/* Actions */}
              <div className="flex items-center space-x-2">
                <button
                  onClick={() => handleOpenForm(customer)}
                  className="flex-1 btn-secondary text-xs py-2"
                  title="Edit Customer"
                >
                  <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                  </svg>
                  Edit
                </button>
                <button
                  onClick={() => handleToggleStatus(customer.id, isCustomerActive(customer))}
                  className={`px-3 py-2 text-white rounded-lg transition-colors text-xs ${
                    isCustomerActive(customer) ? 'bg-orange-500 hover:bg-orange-600' : 'bg-green-500 hover:bg-green-600'
                  }`}
                  title={isCustomerActive(customer) ? 'Deactivate Customer' : 'Activate Customer'}
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d={isCustomerActive(customer) ? "M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728L5.636 5.636m12.728 12.728L18.364 5.636M5.636 18.364l12.728-12.728" : "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"} />
                  </svg>
                </button>
                <button
                  onClick={() => handleDelete(customer.id, customer.name)}
                  className="px-3 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg transition-colors text-xs"
                  title="Delete Customer"
                >
                  <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            </div>
          );
        })}
        </div>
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


      {/* Customer Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
          <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-2xl p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto backdrop-blur-xl">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-headline text-[var(--text-primary)]">
                {editingCustomer ? 'Edit Customer' : 'Add New Customer'}
              </h2>
              <button
                onClick={handleCloseForm}
                className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Basic Information */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-[var(--text-primary)] border-b border-white/10 pb-2">
                    Basic Information
                  </h3>
                  
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Full Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.name}
                      onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                      className="input-modern w-full"
                      placeholder="Enter customer name"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Email Address *
                    </label>
                    <input
                      type="email"
                      required
                      value={formData.email}
                      onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                      className="input-modern w-full"
                      placeholder="Enter email address"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Phone Number
                    </label>
                    <input
                      type="tel"
                      value={formData.phone}
                      onChange={(e) => setFormData(prev => ({ ...prev, phone: e.target.value }))}
                      className="input-modern w-full"
                      placeholder="Enter phone number"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                      Password {editingCustomer ? '(leave blank to keep current)' : '*'}
                    </label>
                    <input
                      type="password"
                      required={!editingCustomer}
                      value={formData.password}
                      onChange={(e) => setFormData(prev => ({ ...prev, password: e.target.value }))}
                      className="input-modern w-full"
                      placeholder={editingCustomer ? "Enter new password or leave blank" : "Enter password"}
                      minLength={8}
                    />
                  </div>
                </div>

                {/* Customer Information */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-[var(--text-primary)] border-b border-white/10 pb-2">
                    Customer Information
                  </h3>

                  <div className="space-y-3">
                    <div className="glass p-4 rounded-xl border border-white/10">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full flex items-center justify-center">
                          <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                          </svg>
                        </div>
                        <div>
                          <h4 className="font-semibold text-[var(--text-primary)]">Customer Profile</h4>
                          <p className="text-sm text-[var(--text-secondary)]">Customer account settings</p>
                        </div>
                      </div>

                      <div className="space-y-3">
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-[var(--text-secondary)]">Account Status:</span>
                          <span className="text-sm font-medium text-green-400">Active</span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-[var(--text-secondary)]">Role:</span>
                          <span className="text-sm font-medium text-[var(--text-primary)]">Customer</span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-sm text-[var(--text-secondary)]">Email Notifications:</span>
                          <span className="text-sm font-medium text-[var(--accent-electric)]">Enabled</span>
                        </div>
                      </div>
                    </div>

                    {editingCustomer && (
                      <div className="glass p-4 rounded-xl border border-white/10">
                        <div className="flex items-center space-x-3 mb-3">
                          <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-orange)] to-[var(--accent-pink)] rounded-full flex items-center justify-center">
                            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                            </svg>
                          </div>
                          <div>
                            <h4 className="font-semibold text-[var(--text-primary)]">Customer Statistics</h4>
                            <p className="text-sm text-[var(--text-secondary)]">Purchase history and metrics</p>
                          </div>
                        </div>

                        <div className="space-y-3">
                          <div className="flex justify-between items-center">
                            <span className="text-sm text-[var(--text-secondary)]">Total Orders:</span>
                            <span className="text-sm font-medium text-[var(--text-primary)]">{editingCustomer.orders_count || 0}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <span className="text-sm text-[var(--text-secondary)]">Total Spent:</span>
                            <span className="text-sm font-medium text-[var(--accent-electric)]">{formatCurrency(editingCustomer.total_spent || 0)}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <span className="text-sm text-[var(--text-secondary)]">Member Since:</span>
                            <span className="text-sm font-medium text-[var(--text-primary)]">
                              {editingCustomer.created_at ? new Date(editingCustomer.created_at).toLocaleDateString() : 'Unknown'}
                            </span>
                          </div>
                        </div>
                      </div>
                    )}

                    <div className="glass p-4 rounded-xl border border-white/10">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-purple)] to-[var(--accent-pink)] rounded-full flex items-center justify-center">
                          <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                        </div>
                        <div>
                          <h4 className="font-semibold text-[var(--text-primary)]">Quick Actions</h4>
                          <p className="text-sm text-[var(--text-secondary)]">Post-creation actions available</p>
                        </div>
                      </div>

                      <div className="space-y-2">
                        <div className="flex items-center space-x-2 text-sm text-[var(--text-secondary)]">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                          </svg>
                          <span>Send welcome email</span>
                        </div>
                        <div className="flex items-center space-x-2 text-sm text-[var(--text-secondary)]">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                          </svg>
                          <span>Add to marketing list</span>
                        </div>
                        <div className="flex items-center space-x-2 text-sm text-[var(--text-secondary)]">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                          </svg>
                          <span>Enable notifications</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Form Actions */}
              <div className="flex items-center justify-end space-x-4 pt-6 border-t border-white/10">
                <button
                  type="button"
                  onClick={handleCloseForm}
                  className="btn-secondary px-6 py-2"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary px-6 py-2"
                >
                  {editingCustomer ? 'Update Customer' : 'Create Customer'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Validation Errors Modal */}
      {showErrorModal && validationErrors && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[var(--bg-secondary)] border border-red-500/30 rounded-2xl p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-red-400 flex items-center">
                <svg className="w-6 h-6 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                Laravel Validation Errors
              </h3>
              <button
                onClick={() => {
                  setShowErrorModal(false);
                  setValidationErrors(null);
                }}
                className="p-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-red-400 transition-colors"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            
            <div className="space-y-4">
              {Object.entries(validationErrors).map(([field, messages]) => {
                const fieldMessages = Array.isArray(messages) ? messages : [messages];
                return (
                  <div key={field} className="glass p-4 rounded-xl border border-red-500/20">
                    <div className="font-semibold text-red-400 mb-2 capitalize">
                      {field.replace(/_/g, ' ')}:
                    </div>
                    <ul className="space-y-1">
                      {fieldMessages.map((message, index) => (
                        <li key={index} className="text-[var(--text-secondary)] text-sm flex items-start">
                          <span className="text-red-400 mr-2">•</span>
                          {message}
                        </li>
                      ))}
                    </ul>
                  </div>
                );
              })}
            </div>
            
            <div className="mt-6 flex justify-end">
              <button
                onClick={() => {
                  setShowErrorModal(false);
                  setValidationErrors(null);
                }}
                className="btn-primary px-6 py-2"
              >
                Got it
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminCustomers;