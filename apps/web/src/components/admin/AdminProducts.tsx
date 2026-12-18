import React, { useState, useEffect, useCallback } from 'react';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProducts } from '../../store/slices/productsSlice';
import { addToast } from '../../store/slices/uiSlice';
import { LoadingSpinner, Card, Button, Input } from '../shared';
import { formatPrice } from '../../utils';
import { adminService } from '../../services/adminService';
import type { Product } from '../../types';

// Extend Product type for admin use with Laravel backend fields
interface AdminProduct extends Product {
  stock_quantity?: number;
  sale_price?: number;
  is_active?: boolean;
  category: any; // Can be string or object
}

interface ProductFormData {
  name: string;
  description: string;
  shortDescription: string;
  price: number;
  salePrice: number;
  category: string;
  stock: number;
  images: string[];
  isActive: boolean;
  sku: string;
}

const AdminProducts: React.FC = () => {
  const dispatch = useAppDispatch();
  const { isLoading } = useAppSelector((state) => state.products);
  const [adminCategories, setAdminCategories] = useState<string[]>([]);
  const [loadingCategories, setLoadingCategories] = useState(true);
  
  const [products, setProducts] = useState<AdminProduct[]>([]);
  const [totalProducts, setTotalProducts] = useState(0);
  const [loadingProducts, setLoadingProducts] = useState(false);
  const [isInitialLoad, setIsInitialLoad] = useState(true);
  
  const [showModal, setShowModal] = useState(false);
  const [editingProduct, setEditingProduct] = useState<any | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [searchQuery, setSearchQuery] = useState(''); // This will be used for API calls
  const [selectedCategory, setSelectedCategory] = useState('');
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'inactive'>('all');
  const [sortBy, setSortBy] = useState('name');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(10);
  const [viewMode, setViewMode] = useState<'table' | 'grid'>('table');
  const [selectedProducts, setSelectedProducts] = useState<string[]>([]);

  const [formData, setFormData] = useState<ProductFormData>({
    name: '',
    description: '',
    shortDescription: '',
    price: 0,
    salePrice: 0,
    category: '',
    stock: 0,
    images: ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'],
    isActive: true,
    sku: '',
  });

  const [validationErrors, setValidationErrors] = useState<any>(null);
  const [showErrorModal, setShowErrorModal] = useState(false);

  // Fetch admin categories directly from admin API
  const fetchAdminCategories = useCallback(async () => {
    setLoadingCategories(true);
    try {
      console.log('🔄 Fetching admin categories from /admin/categories...');
      const response = await adminService.getAllCategories();
      const categoryNames = response.data.map((cat: any) => cat.name);
      setAdminCategories(categoryNames);
      console.log('✅ Admin categories loaded:', categoryNames);
    } catch (error) {
      console.error('❌ Failed to fetch admin categories:', error);
      // Fallback to default categories
      setAdminCategories(['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories']);
    } finally {
      setLoadingCategories(false);
    }
  }, []);  // Remove dependency to prevent infinite loops

  // Refresh categories function  
  const refreshCategories = useCallback(() => {
    console.log('🔄 Refreshing admin categories...');
    setLoadingCategories(false); // Reset loading state
    fetchAdminCategories();
  }, [fetchAdminCategories]);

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

  const fetchAdminProducts = useCallback(async () => {
    setLoadingProducts(true);
    try {
      const response = await adminService.getProducts({
        page: currentPage,
        limit: itemsPerPage,
        search: searchQuery,
        category: selectedCategory,
        status: statusFilter,
        sortBy: sortBy,
        sortOrder: sortOrder
      });
      setProducts(response.products);
      setTotalProducts(response.total);
    } catch (error) {
      console.error('Failed to fetch admin products:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: 'Failed to load products. Please try again.',
      }));
    } finally {
      setLoadingProducts(false);
      setIsInitialLoad(false);
    }
  }, [currentPage, searchQuery, selectedCategory, statusFilter, sortBy, sortOrder, itemsPerPage, dispatch]);

  useEffect(() => {
    fetchAdminProducts();
  }, [fetchAdminProducts]);

  useEffect(() => {
    fetchAdminCategories();
  }, [fetchAdminCategories]);

  // Reset to page 1 when filters change
  useEffect(() => {
    if (currentPage !== 1) {
      setCurrentPage(1);
    }
  }, [searchQuery, selectedCategory, statusFilter, sortBy, sortOrder, currentPage]);

  // Listen for changes in category count to refresh when categories are added/removed
  useEffect(() => {
    console.log('📊 Admin categories changed, count:', adminCategories.length);
  }, [adminCategories.length]);

  // Remove window focus listener as it causes excessive API calls

  // Categories are now fetched from backend or use fallback

  // Products are already filtered, sorted and paginated by the backend
  const filteredProducts = products;
  const paginatedProducts = products; // No need for client-side pagination
  const totalPages = Math.ceil(totalProducts / itemsPerPage); // Use totalProducts from server

  const handleOpenModal = (product?: any) => {
    if (product) {
      setEditingProduct(product);
      setFormData({
        name: product.name,
        description: product.description,
        shortDescription: product.short_description || '',
        price: product.price,
        salePrice: product.sale_price || 0,
        category: typeof product.category === 'object' ? product.category.name : product.category,
        stock: product.stock_quantity || product.stock || 0,
        images: product.images || [],
        isActive: product.is_active ?? true,
        sku: product.sku || '',
      });
    } else {
      setEditingProduct(null);
      setFormData({
        name: '',
        description: '',
        shortDescription: '',
        price: 0,
        salePrice: 0,
        category: '',
        stock: 0,
        images: ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'],
        isActive: true,
        sku: '',
      });
    }
    setShowModal(true);
  };

  const handleCloseModal = () => {
    setShowModal(false);
    setEditingProduct(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      if (editingProduct) {
        await adminService.updateProduct(editingProduct.id, formData);
        dispatch(addToast({
          type: 'success',
          title: 'Product Updated',
          message: `${formData.name} has been updated successfully.`,
        }));
      } else {
        await adminService.createProduct(formData);
        dispatch(addToast({
          type: 'success',
          title: 'Product Created',
          message: `${formData.name} has been created successfully.`,
        }));
      }
      
      handleCloseModal();
      fetchAdminProducts();
    } catch (error: any) {
      console.error('Product save error:', error);
      
      let errorMessage = 'Failed to save product. Please try again.';
      
      // More specific error messages based on the response
      if (error.response?.data?.errors) {
        // Show detailed Laravel validation errors
        const errors = error.response.data.errors;
        setValidationErrors(errors);
        setShowErrorModal(true);
        
        const errorMessages = [];
        for (const [field, messages] of Object.entries(errors)) {
          const fieldMessages = Array.isArray(messages) ? messages : [messages];
          errorMessages.push(`${field}: ${fieldMessages.join(', ')}`);
        }
        
        errorMessage = `Validation failed. Click to see details.`;
        
        // Also show in console in a readable format
        console.group('📋 Laravel Validation Errors:');
        for (const [field, messages] of Object.entries(errors)) {
          const fieldMessages = Array.isArray(messages) ? messages : [messages];
          console.error(`❌ ${field}:`, fieldMessages);
        }
        console.groupEnd();
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.status === 422) {
        errorMessage = 'Validation failed. Please check your input fields.';
      } else if (error.response?.status === 401) {
        errorMessage = 'You are not authorized to perform this action.';
      } else if (error.response?.status === 500) {
        errorMessage = 'Server error. Please contact support.';
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: errorMessage,
      }));
    }
  };

  const handleDelete = async (productId: string) => {
    if (window.confirm('Are you sure you want to delete this product?')) {
      try {
        await adminService.deleteProduct(productId);
        dispatch(addToast({
          type: 'success',
          title: 'Product Deleted',
          message: 'Product has been deleted successfully.',
        }));
        fetchAdminProducts();
      } catch (error) {
        dispatch(addToast({
          type: 'error',
          title: 'Error',
          message: 'Failed to delete product. Please try again.',
        }));
      }
    }
  };


  const handleImageChange = (index: number, value: string) => {
    setFormData(prev => ({
      ...prev,
      images: prev.images.map((img, i) => i === index ? value : img)
    }));
  };

  const handleAddImage = () => {
    setFormData(prev => ({
      ...prev,
      images: [...prev.images, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400']
    }));
  };

  const handleRemoveImage = (index: number) => {
    setFormData(prev => ({
      ...prev,
      images: prev.images.filter((_, i) => i !== index)
    }));
  };

  const handleSelectAll = () => {
    if (selectedProducts.length === paginatedProducts.length) {
      setSelectedProducts([]);
    } else {
      setSelectedProducts(paginatedProducts.map(p => p.id));
    }
  };

  const handleSelectProduct = (productId: string) => {
    setSelectedProducts(prev => 
      prev.includes(productId) 
        ? prev.filter(id => id !== productId)
        : [...prev, productId]
    );
  };

  const handleBulkDelete = async () => {
    if (selectedProducts.length === 0) return;
    
    if (window.confirm(`Delete ${selectedProducts.length} selected products?`)) {
      try {
        await Promise.all(selectedProducts.map(id => adminService.deleteProduct(id)));
        dispatch(addToast({
          type: 'success',
          title: 'Products Deleted',
          message: `${selectedProducts.length} products have been deleted successfully.`,
        }));
        setSelectedProducts([]);
        fetchAdminProducts();
      } catch (error) {
        dispatch(addToast({
          type: 'error',
          title: 'Error',
          message: 'Failed to delete products. Please try again.',
        }));
      }
    }
  };

  // Show loading skeleton only for initial load
  if (isInitialLoad) {
    return (
      <div className="space-y-8 animate-pulse">
        <div className="h-32 bg-white/10 rounded-2xl"></div>
        <div className="h-20 bg-white/10 rounded-2xl"></div>
        <div className="h-96 bg-white/10 rounded-2xl"></div>
        <div className="flex justify-center">
          <LoadingSpinner size="lg" message="Loading products..." />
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
            <div className="w-16 h-16 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
              </svg>
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gradient leading-tight mb-2">
                Products Management
              </h1>
              <div className="flex items-center space-x-4 text-sm text-[var(--text-secondary)]">
                <span>Total: {totalProducts} products</span>
                <span>•</span>
                <span className="text-orange-400">Low Stock: {products.filter(p => (Number(p.stock_quantity || p.stock) || 0) < 10 && (Number(p.stock_quantity || p.stock) || 0) > 0).length}</span>
                <span>•</span>
                <span className="text-red-400">Out of Stock: {products.filter(p => (Number(p.stock_quantity || p.stock) || 0) === 0).length}</span>
              </div>
            </div>
          </div>
          
          <div className="flex items-center space-x-3">
            {selectedProducts.length > 0 && (
              <div className="flex items-center space-x-2">
                <span className="text-sm text-[var(--text-secondary)]">
                  {selectedProducts.length} selected
                </span>
                <Button
                  variant="danger"
                  size="sm"
                  onClick={handleBulkDelete}
                  icon={
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  }
                >
                  Delete Selected
                </Button>
              </div>
            )}
            
            {/* View Toggle */}
            <div className="flex items-center glass rounded-xl p-1 border border-white/20">
              <button
                onClick={() => setViewMode('table')}
                className={`p-2 rounded-lg transition-all duration-300 ${
                  viewMode === 'table'
                    ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                    : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                }`}
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 10h18M3 6h18m-9 8h9" />
                </svg>
              </button>
              <button
                onClick={() => setViewMode('grid')}
                className={`p-2 rounded-lg transition-all duration-300 ${
                  viewMode === 'grid'
                    ? 'bg-[var(--accent-electric)] text-white shadow-lg'
                    : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10'
                }`}
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                </svg>
              </button>
            </div>
            
            <Button
              variant="primary"
              onClick={() => handleOpenModal()}
              icon={
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
              }
            >
              Add Product
            </Button>
          </div>
        </div>
      </Card>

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
              <p className="text-sm text-gray-400">Search and filter your products</p>
            </div>
          </div>
          <button
            onClick={() => {
              setSearchTerm('');
              setSearchQuery('');
              setSelectedCategory('');
              setStatusFilter('all');
              setSortBy('name');
              setSortOrder('asc');
            }}
            className="btn-secondary px-4 py-2 flex items-center space-x-2"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
            <span>Clear All</span>
          </button>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6 mb-6">
          {/* Search Input */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300">
              Search Products
            </label>
            <div className="relative">
              <input
                type="text"
                placeholder="Search products..."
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

          {/* Category Filter */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-gray-300 flex items-center justify-between">
              <span>Category</span>
              <span className="text-xs text-gray-500">{adminCategories.length} available</span>
            </label>
            <div className="relative">
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="input-modern pr-12 w-full"
              >
                <option value="">All Categories</option>
                {adminCategories.map(category => (
                  <option key={category} value={category}>{category}</option>
                ))}
              </select>
              <button
                onClick={refreshCategories}
                disabled={loadingCategories}
                className="absolute right-2 top-1/2 transform -translate-y-1/2 p-1.5 rounded-lg bg-[var(--accent-electric)]/20 text-[var(--accent-electric)] hover:bg-[var(--accent-electric)]/30 transition-all duration-200 disabled:opacity-50"
                title="Refresh categories"
              >
                <svg className={`w-4 h-4 ${loadingCategories ? 'animate-spin' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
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
              <option value="name">📝 Name</option>
              <option value="price">💰 Price</option>
              <option value="stock_quantity">📦 Stock</option>
              <option value="created_at">📅 Date Created</option>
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
                {totalProducts} Total Products
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-orange-400 rounded-full"></div>
              <span className="text-orange-400 font-medium">
                {products.filter(p => (p.stock_quantity || p.stock || 0) < 10 && (p.stock_quantity || p.stock || 0) > 0).length} Low Stock
              </span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-red-400 rounded-full"></div>
              <span className="text-red-400 font-medium">
                {products.filter(p => (p.stock_quantity || p.stock || 0) === 0).length} Out of Stock
              </span>
            </div>
          </div>
          <div className="flex items-center space-x-2 text-sm text-gray-400">
            <span>Page {currentPage} of {totalPages}</span>
            {loadingProducts && (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
                <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Products Table/Grid View */}
      {viewMode === 'table' ? (
        <Card variant="glass" className="overflow-hidden animate-fade-in-up" style={{animationDelay: '0.2s'}}>
          {/* Non-blocking loading indicator */}
          {loadingProducts && (
            <div className="flex items-center justify-center space-x-2 py-3 border-b border-white/10">
              <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
              <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              <span className="text-sm text-[var(--text-secondary)] font-medium">Updating products...</span>
            </div>
          )}
          <div className={`overflow-x-auto transition-opacity duration-300 ${loadingProducts ? 'opacity-50' : 'opacity-100'}`}>
            <table className="w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="text-left py-4 px-6">
                    <input
                      type="checkbox"
                      checked={selectedProducts.length === paginatedProducts.length && paginatedProducts.length > 0}
                      onChange={handleSelectAll}
                      className="rounded border-white/30 text-[var(--accent-electric)] focus:ring-[var(--accent-electric)] bg-transparent"
                    />
                  </th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Product</th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Category</th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Price</th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Stock</th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Status</th>
                  <th className="text-left py-4 px-6 text-sm font-semibold text-[var(--text-primary)]">Actions</th>
                </tr>
              </thead>
              <tbody>
                {paginatedProducts.map((product, index) => (
                  <tr
                    key={product.id}
                    className="border-b border-white/5 hover:bg-white/5 transition-all duration-300 animate-fade-in-up group"
                    style={{animationDelay: `${index * 0.05}s`}}
                  >
                    <td className="py-4 px-6">
                      <input
                        type="checkbox"
                        checked={selectedProducts.includes(product.id)}
                        onChange={() => handleSelectProduct(product.id)}
                        className="rounded border-white/30 text-[var(--accent-electric)] focus:ring-[var(--accent-electric)] bg-transparent"
                      />
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex items-center space-x-4">
                        <div className="w-12 h-12 rounded-xl overflow-hidden bg-white/10 flex-shrink-0">
                          <img
                            src={product.images && product.images.length > 0 ? product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=48&h=48&fit=crop'}
                            alt={product.name}
                            className="w-full h-full object-cover"
                            onError={(e) => {
                              (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=48&h=48&fit=crop';
                            }}
                          />
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="text-sm font-semibold text-[var(--text-primary)] truncate group-hover:text-[var(--accent-electric)] transition-colors">
                            {product.name}
                          </p>
                          <p className="text-xs text-[var(--text-secondary)] truncate">
                            {product.sku || 'No SKU'}
                          </p>
                        </div>
                      </div>
                    </td>
                    <td className="py-4 px-6">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-[var(--accent-purple)]/20 text-[var(--accent-purple)] border border-[var(--accent-purple)]/30">
                        {typeof product.category === 'object' && product.category !== null ? (product.category as any)?.name || 'Unknown' : product.category || 'Unknown'}
                      </span>
                    </td>
                    <td className="py-4 px-6">
                      <div className="space-y-1">
                        <p className="text-sm font-bold text-[var(--accent-electric)]">
                          {product.sale_price && product.sale_price !== product.price ? formatPrice(product.sale_price) : formatPrice(product.price)}
                        </p>
                        {product.sale_price && product.sale_price !== product.price && (
                          <p className="text-xs text-[var(--text-secondary)] line-through">
                            {formatPrice(product.price)}
                          </p>
                        )}
                      </div>
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex items-center space-x-2">
                        <div className={`w-2 h-2 rounded-full ${
                          (product.stock_quantity || product.stock || 0) > 10 ? 'bg-green-400' :
                          (product.stock_quantity || product.stock || 0) > 0 ? 'bg-orange-400' : 'bg-red-400'
                        }`}></div>
                        <span className={`text-sm font-medium ${
                          (product.stock_quantity || product.stock || 0) > 10 ? 'text-green-400' :
                          (product.stock_quantity || product.stock || 0) > 0 ? 'text-orange-400' : 'text-red-400'
                        }`}>
                          {product.stock_quantity || product.stock || 0}
                        </span>
                      </div>
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex flex-col space-y-1">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                          (product.stock_quantity || product.stock || 0) > 10 ? 'status-success' :
                          (product.stock_quantity || product.stock || 0) > 0 ? 'status-warning' : 'status-error'
                        }`}>
                          {(product.stock_quantity || product.stock || 0) > 10 ? 'In Stock' :
                           (product.stock_quantity || product.stock || 0) > 0 ? 'Low Stock' : 'Out of Stock'}
                        </span>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                          (product.is_active ?? true) ? 'bg-green-900/20 text-green-400 border border-green-500/30' : 'bg-red-900/20 text-red-400 border border-red-500/30'
                        }`}>
                          {(product.is_active ?? true) ? 'Active' : 'Inactive'}
                        </span>
                      </div>
                    </td>
                    <td className="py-4 px-6">
                      <div className="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleOpenModal(product)}
                          icon={
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                            </svg>
                          }
                        >
                          Edit
                        </Button>
                        <Button
                          variant="danger"
                          size="sm"
                          onClick={() => handleDelete(product.id)}
                          icon={
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                            </svg>
                          }
                        />
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      ) : (
        /* Grid View */
        <div className="space-y-4">
          {/* Non-blocking loading indicator for grid */}
          {loadingProducts && (
            <div className="flex items-center justify-center space-x-2 py-3">
              <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
              <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              <span className="text-sm text-[var(--text-secondary)] font-medium">Updating products...</span>
            </div>
          )}
          <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6 transition-opacity duration-300 ${loadingProducts ? 'opacity-50' : 'opacity-100'}`}>
          {paginatedProducts.map((product, index) => (
            <Card key={product.id} variant="glass" className="hover:scale-105 transition-all duration-300 animate-fade-in-up group" style={{animationDelay: `${index * 0.1}s`}}>
              {/* Product Image */}
              <div className="relative mb-4">
                <div className="relative">
                  <input
                    type="checkbox"
                    checked={selectedProducts.includes(product.id)}
                    onChange={() => handleSelectProduct(product.id)}
                    className="absolute top-3 left-3 rounded border-white/30 text-[var(--accent-electric)] focus:ring-[var(--accent-electric)] bg-white/10 backdrop-blur-sm z-10"
                  />
                  <img
                    src={product.images && product.images.length > 0 ? product.images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop'}
                    alt={product.name}
                    className="w-full h-48 object-cover rounded-xl"
                    onError={(e) => {
                      (e.target as HTMLImageElement).src = 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop';
                    }}
                  />
                  <div className="absolute top-3 right-3 flex flex-col space-y-1">
                    <div className={`px-3 py-1 text-xs font-bold rounded-full glass backdrop-blur-xl border border-white/20 ${
                      (product.stock_quantity || product.stock || 0) > 10 ? 'text-green-400' : 
                      (product.stock_quantity || product.stock || 0) > 0 ? 'text-orange-400' : 'text-red-400'
                    }`}>
                      {(product.stock_quantity || product.stock || 0) > 0 ? `${product.stock_quantity || product.stock} in stock` : 'Out of stock'}
                    </div>
                    <div className={`px-3 py-1 text-xs font-bold rounded-full glass backdrop-blur-xl border border-white/20 ${
                      (product.is_active ?? true) ? 'text-green-400' : 'text-red-400'
                    }`}>
                      {(product.is_active ?? true) ? 'Active' : 'Inactive'}
                    </div>
                  </div>
                </div>
              </div>

              {/* Product Info */}
              <div className="space-y-3">
                <div>
                  <h3 className="font-semibold text-[var(--text-primary)] truncate group-hover:text-[var(--accent-electric)] transition-colors">
                    {product.name}
                  </h3>
                  <p className="text-sm text-[var(--text-secondary)]">{typeof product.category === 'object' ? product.category.name : product.category}</p>
                </div>

                <div className="flex items-center space-x-2">
                  <span className="text-lg font-bold text-[var(--accent-electric)]">
                    {product.sale_price && product.sale_price !== product.price ? formatPrice(product.sale_price) : formatPrice(product.price)}
                  </span>
                  {product.sale_price && product.sale_price !== product.price && (
                    <span className="text-sm text-[var(--text-secondary)] line-through">
                      {formatPrice(product.price)}
                    </span>
                  )}
                </div>

                <p className="text-xs text-[var(--text-secondary)] line-clamp-2">
                  {product.description}
                </p>

                {/* Actions */}
                <div className="flex items-center space-x-2 pt-2 opacity-0 group-hover:opacity-100 transition-all duration-300">
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => handleOpenModal(product)}
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                      </svg>
                    }
                    fullWidth
                  >
                    Edit
                  </Button>
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => handleDelete(product.id)}
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                      </svg>
                    }
                  />
                </div>
              </div>
            </Card>
          ))}
          </div>
        </div>
      )}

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

      {/* Product Form Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
          <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-2xl p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto backdrop-blur-xl">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-headline text-text-primary">
                {editingProduct ? 'Edit Product' : 'Add New Product'}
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

            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Basic Information */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-text-primary border-b border-border-primary pb-2">
                    Basic Information
                  </h3>
                  
                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Product Name *
                    </label>
                    <input
                      type="text"
                      required
                      value={formData.name}
                      onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                      className="input-modern w-full"
                      placeholder="Enter product name"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Description *
                    </label>
                    <textarea
                      required
                      rows={4}
                      value={formData.description}
                      onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                      className="input-modern w-full resize-none"
                      placeholder="Enter product description"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Short Description
                    </label>
                    <textarea
                      rows={2}
                      value={formData.shortDescription}
                      onChange={(e) => setFormData(prev => ({ ...prev, shortDescription: e.target.value }))}
                      className="input-modern w-full resize-none"
                      placeholder="Enter short product description"
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Price *
                      </label>
                      <input
                        type="number"
                        required
                        min="0"
                        step="0.01"
                        value={formData.price}
                        onChange={(e) => setFormData(prev => ({ ...prev, price: parseFloat(e.target.value) || 0 }))}
                        className="input-modern w-full"
                        placeholder="0.00"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        Sale Price
                      </label>
                      <input
                        type="number"
                        min="0"
                        step="0.01"
                        value={formData.salePrice}
                        onChange={(e) => setFormData(prev => ({ ...prev, salePrice: parseFloat(e.target.value) || 0 }))}
                        className="input-modern w-full"
                        placeholder="0.00"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2 flex items-center justify-between">
                        <span>Category *</span>
                        <button
                          type="button"
                          onClick={refreshCategories}
                          className="text-xs px-2 py-1 rounded bg-[var(--accent-electric)]/20 text-[var(--accent-electric)] hover:bg-[var(--accent-electric)]/30 transition-all duration-200 flex items-center space-x-1"
                          title="Refresh categories"
                        >
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                          </svg>
                          <span>Refresh</span>
                        </button>
                      </label>
                      <select
                        required
                        value={formData.category}
                        onChange={(e) => setFormData(prev => ({ ...prev, category: e.target.value }))}
                        className="input-modern w-full"
                      >
                        <option value="">Select category ({adminCategories.length} available)</option>
                        {adminCategories.map(category => (
                          <option key={category} value={category}>{category}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-text-secondary mb-2">
                        SKU
                      </label>
                      <input
                        type="text"
                        value={formData.sku}
                        onChange={(e) => setFormData(prev => ({ ...prev, sku: e.target.value }))}
                        className="input-modern w-full"
                        placeholder="Enter SKU or leave blank for auto-generation"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Stock Quantity *
                    </label>
                    <input
                      type="number"
                      required
                      min="0"
                      value={formData.stock}
                      onChange={(e) => setFormData(prev => ({ ...prev, stock: parseInt(e.target.value) || 0 }))}
                      className="input-modern w-full"
                      placeholder="0"
                    />
                  </div>

                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="isActive"
                      checked={formData.isActive}
                      onChange={(e) => setFormData(prev => ({ ...prev, isActive: e.target.checked }))}
                      className="h-4 w-4 text-accent-electric focus:ring-accent-electric border-border-primary rounded"
                    />
                    <label htmlFor="isActive" className="ml-2 block text-sm text-text-secondary">
                      Product is active and visible to customers
                    </label>
                  </div>
                </div>

                {/* Additional Information */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-text-primary border-b border-border-primary pb-2">
                    Additional Information
                  </h3>

                  {/* Images */}
                  <div>
                    <label className="block text-sm font-medium text-text-secondary mb-2">
                      Product Images
                    </label>
                    <div className="space-y-2">
                      {formData.images.map((image, index) => (
                        <div key={index} className="flex items-center space-x-2">
                          <input
                            type="url"
                            value={image}
                            onChange={(e) => handleImageChange(index, e.target.value)}
                            className="input-modern flex-1"
                            placeholder="Enter image URL"
                          />
                          {formData.images.length > 1 && (
                            <button
                              type="button"
                              onClick={() => handleRemoveImage(index)}
                              className="text-error hover:text-error-light transition-colors"
                            >
                              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                              </svg>
                            </button>
                          )}
                        </div>
                      ))}
                      <button
                        type="button"
                        onClick={handleAddImage}
                        className="btn-secondary text-sm py-2 px-4"
                      >
                        Add Image URL
                      </button>
                    </div>
                  </div>

                </div>
              </div>

              {/* Form Actions */}
              <div className="flex items-center justify-end space-x-4 pt-6 border-t border-border-primary">
                <button
                  type="button"
                  onClick={handleCloseModal}
                  className="btn-secondary px-6 py-2"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary px-6 py-2"
                >
                  {editingProduct ? 'Update Product' : 'Create Product'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Validation Errors Modal */}
      {showErrorModal && validationErrors && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-[var(--bg-card)] border border-red-500/30 rounded-2xl p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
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

export default AdminProducts;