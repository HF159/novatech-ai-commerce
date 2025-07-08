import api from './api';

interface DashboardStats {
  revenue: {
    thisMonth: number;
    lastMonth: number;
    change: number;
    today: number;
  };
  orders: {
    thisMonth: number;
    lastMonth: number;
    change: number;
  };
  customers: {
    total: number;
    new: number;
    change: number;
  };
  products: {
    total: number;
    lowStock: number;
    outOfStock: number;
  };
  recentOrders: any[];
  topProducts: any[];
  revenueGraph: Array<{ day: string; date: string; amount: number; percentage: number }>;
  activeUsers: number;
  uptime: number;
}

interface AdminUser {
  id: string;
  name: string;
  email: string;
  role: string;
  lastLogin: string;
  status: 'active' | 'inactive';
  permissions: string[];
}

interface AdminOrder {
  id: string;
  customerName: string;
  customerEmail: string;
  total: number;
  subtotal?: number;
  tax?: number;
  shipping?: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  createdAt: string;
  items: any[];
  shippingAddress?: any;
}


export class AdminService {
  private categoriesCache: any[] | null = null;
  private cacheTimestamp: number = 0;
  private readonly CACHE_DURATION = 5 * 60 * 1000; // 5 minutes
  async getDashboardStats(): Promise<DashboardStats> {
    try {
      console.log('🔄 Fetching real dashboard stats from Laravel API...');
      const response = await api.get('/admin/dashboard/stats');
      console.log('✅ Real dashboard data loaded:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Laravel admin dashboard endpoint failed:', error);
      console.warn('🔄 Falling back to mock data for development');
      
      // Log the specific error for debugging
      if (error.response) {
        console.error('API Response Error:', error.response.status, error.response.data);
      } else if (error.request) {
        console.error('Network Error:', error.message);
      }
      
      // Return comprehensive mock data for development
      return {
        revenue: {
          thisMonth: 125430,
          lastMonth: 98760,
          change: 27.2,
          today: 3250
        },
        orders: {
          thisMonth: 1247,
          lastMonth: 1089,
          change: 14.5
        },
        customers: {
          total: 8934,
          new: 234,
          change: 8.7
        },
        products: {
          total: 456,
          lowStock: 12,
          outOfStock: 3
        },
        recentOrders: [
          { id: '1', userId: 'user123', total: 299.99, status: 'delivered', createdAt: '2025-07-01T10:00:00Z' },
          { id: '2', userId: 'user456', total: 159.99, status: 'processing', createdAt: '2025-07-01T09:30:00Z' }
        ],
        topProducts: [
          { id: '1', name: 'Gaming Laptop RTX 4070', sales: 156, revenue: 249999 },
          { id: '2', name: 'iPhone 15 Pro Max', sales: 142, revenue: 169999 }
        ],
        revenueGraph: [
          { day: 'Mon', date: '2025-07-02', amount: 12400, percentage: 85 },
          { day: 'Tue', date: '2025-07-03', amount: 15600, percentage: 92 },
          { day: 'Wed', date: '2025-07-04', amount: 11200, percentage: 78 },
          { day: 'Thu', date: '2025-07-05', amount: 18900, percentage: 100 },
          { day: 'Fri', date: '2025-07-06', amount: 16800, percentage: 95 },
          { day: 'Sat', date: '2025-07-07', amount: 14300, percentage: 88 },
          { day: 'Sun', date: '2025-07-08', amount: 13700, percentage: 82 }
        ],
        activeUsers: 24,
        uptime: 99.9
      };
    }
  }

  async getUsers(params?: {
    page?: number;
    limit?: number;
    search?: string;
    role?: string;
  }): Promise<{ users: AdminUser[]; total: number; totalPages: number }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit; // Laravel expects 'per_page', not 'limit'
      if (params?.search) laravelParams.search = params.search;
      if (params?.role) laravelParams.role = params.role;
      
      console.log('Fetching users with params:', laravelParams);
      const response = await api.get('/admin/users', { params: laravelParams });
      console.log('Users API response:', response.data);
      
      // Handle different Laravel response formats
      if (response.data.data && Array.isArray(response.data.data)) {
        // Laravel paginated response format
        return {
          users: response.data.data,
          total: response.data.total || response.data.data.length,
          totalPages: response.data.last_page || 1
        };
      } else if (response.data.users && Array.isArray(response.data.users)) {
        // Direct users array format
        return {
          users: response.data.users,
          total: response.data.total || response.data.users.length,
          totalPages: response.data.totalPages || 1
        };
      } else if (Array.isArray(response.data)) {
        // Direct array response
        return {
          users: response.data,
          total: response.data.length,
          totalPages: 1
        };
      } else {
        console.warn('Unexpected users API response format:', response.data);
        return { users: [], total: 0, totalPages: 0 };
      }
    } catch (error: unknown) {
      console.error('Failed to fetch users:', error);
      console.error('Error details:', (error as any)?.response?.data);
      return { users: [], total: 0, totalPages: 0 };
    }
  }

  async getOrders(params?: {
    page?: number;
    limit?: number;
    search?: string;
    status?: string;
  }): Promise<{ orders: AdminOrder[]; total: number; totalPages: number }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit; // Laravel expects 'per_page', not 'limit'
      if (params?.search) laravelParams.search = params.search;
      if (params?.status) laravelParams.status = params.status;
      
      const response = await api.get('/admin/orders', { params: laravelParams });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch orders:', error);
      // Return mock data as fallback
      return {
        orders: [
          {
            id: '1',
            customerName: 'John Doe',
            customerEmail: 'john.doe@example.com',
            total: 299.99,
            subtotal: 249.99,
            tax: 20.00,
            shipping: 30.00,
            status: 'pending',
            createdAt: '2024-01-15T10:30:00Z',
            shippingAddress: {
              firstName: 'John',
              lastName: 'Doe',
              address: '123 Main St',
              city: 'New York',
              state: 'NY',
              zipCode: '10001',
              country: 'USA'
            },
            items: [
              {
                productName: 'Gaming Laptop RTX 4070',
                productImage: 'https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=400',
                quantity: 1,
                price: 249.99,
                total: 249.99
              }
            ]
          },
          {
            id: '2',
            customerName: 'Jane Smith',
            customerEmail: 'jane.smith@example.com',
            total: 199.99,
            subtotal: 169.99,
            tax: 13.60,
            shipping: 16.40,
            status: 'processing',
            createdAt: '2024-01-14T09:15:00Z',
            shippingAddress: {
              firstName: 'Jane',
              lastName: 'Smith',
              address: '456 Oak Ave',
              city: 'Los Angeles',
              state: 'CA',
              zipCode: '90210',
              country: 'USA'
            },
            items: [
              {
                productName: 'iPhone 15 Pro Max',
                productImage: 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400',
                quantity: 1,
                price: 169.99,
                total: 169.99
              }
            ]
          }
        ],
        total: 2,
        totalPages: 1
      };
    }
  }

  async createUser(userData: {
    firstName: string;
    lastName: string;
    email: string;
    role: string;
    password: string;
  }): Promise<any> {
    try {
      console.log('Creating user with data:', userData);
      
      // Transform data to match Laravel backend expectations
      const laravelData = {
        name: `${userData.firstName} ${userData.lastName}`,
        firstName: userData.firstName,
        lastName: userData.lastName,
        email: userData.email,
        role: userData.role,
        password: userData.password,
        password_confirmation: userData.password, // Laravel typically requires password confirmation
      };
      
      console.log('Transformed data for Laravel:', laravelData);
      const response = await api.post('/admin/users', laravelData);
      console.log('User created successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Failed to create user:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      console.error('Validation errors:', error.response?.data?.errors);
      
      // If it's a network error or 404/500 (Laravel backend not running), provide a mock response
      if (error.code === 'ERR_NETWORK' || 
          error.message?.includes('Network Error') ||
          error.response?.status === 404 ||
          error.response?.status === 500) {
        console.warn('Laravel backend not available, creating mock user for testing');
        // Return a mock successful response for testing
        const mockUser = {
          id: Math.random().toString(36).substr(2, 9),
          name: `${userData.firstName} ${userData.lastName}`,
          email: userData.email,
          role: userData.role,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        };
        return { user: mockUser };
      }
      
      throw error;
    }
  }

  async updateOrderStatus(orderId: string, status: string): Promise<AdminOrder> {
    try {
      const response = await api.patch(`/admin/orders/${orderId}/status`, { status });
      return response.data;
    } catch (error: any) {
      console.error('Failed to update order status:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  // User Management Methods
  async updateUser(userId: string, userData: {
    firstName?: string;
    lastName?: string;
    email?: string;
    role?: string;
    status?: 'active' | 'inactive';
  }): Promise<AdminUser> {
    try {
      // Transform frontend data to Laravel format
      const laravelData: any = {};
      if (userData.firstName && userData.lastName) {
        laravelData.name = `${userData.firstName} ${userData.lastName}`;
      }
      if (userData.email) laravelData.email = userData.email;
      if (userData.role) laravelData.role = userData.role;
      if (userData.status) laravelData.status = userData.status;

      const response = await api.put(`/admin/users/${userId}`, laravelData);
      return response.data;
    } catch (error: any) {
      console.error('Failed to update user:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async deleteUser(userId: string): Promise<void> {
    try {
      await api.delete(`/admin/users/${userId}`);
    } catch (error: any) {
      console.error('Failed to delete user:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async getUserById(userId: string): Promise<AdminUser> {
    try {
      const response = await api.get(`/admin/users/${userId}`);
      return response.data;
    } catch (error: any) {
      console.error('Failed to get user:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async toggleUserStatus(userId: string, status: 'active' | 'inactive'): Promise<AdminUser> {
    try {
      const response = await api.patch(`/admin/users/${userId}/status`, { status });
      return response.data;
    } catch (error: any) {
      console.error('Failed to toggle user status:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async resetUserPassword(userId: string, newPassword: string): Promise<void> {
    try {
      await api.patch(`/admin/users/${userId}/password`, { 
        password: newPassword,
        password_confirmation: newPassword
      });
    } catch (error: any) {
      console.error('Failed to reset user password:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async getUserRoles(): Promise<any[]> {
    try {
      const response = await api.get('/admin/roles');
      return response.data;
    } catch (error: any) {
      console.error('Failed to get user roles:', error);
      console.error('Error response:', error.response?.data);
      
      // Return mock roles as fallback
      return [
        {
          id: 1,
          name: 'admin',
          display_name: 'Administrator',
          description: 'Full administrative access to all system features',
          permissions: ['*']
        },
        {
          id: 2,
          name: 'manager',
          display_name: 'Manager',
          description: 'Management access to products, orders, and customers',
          permissions: ['products.manage', 'orders.manage', 'customers.view']
        },
        {
          id: 3,
          name: 'moderator',
          display_name: 'Moderator',
          description: 'Limited access to moderate content and reviews',
          permissions: ['reviews.moderate', 'content.manage']
        }
      ];
    }
  }

  // Settings Management Methods
  async getSettings(): Promise<any> {
    try {
      const response = await api.get('/admin/settings');
      return response.data;
    } catch (error: any) {
      console.error('Failed to get settings:', error);
      console.error('Error response:', error.response?.data);
      
      // Return mock settings as fallback
      return {
        store_name: 'TechStore Pro',
        store_description: 'Premium electronics and gadgets',
        store_email: 'admin@techstore.com',
        store_phone: '+1 (555) 123-4567',
        store_address: '123 Tech Street, Silicon Valley, CA 94000',
        business_hours: '9:00 AM - 6:00 PM',
        timezone: 'America/Los_Angeles',
        currency: 'USD',
        tax_rate: 8.25,
        shipping_cost: 9.99,
        maintenance_mode: false,
        maintenance_message: "We're currently performing scheduled maintenance to improve your shopping experience. We'll be back online shortly. Thank you for your patience!",
        maintenance_completion_time: '',
        two_factor_enabled: true,
        password_min_length: 8,
        session_timeout: 30,
        max_login_attempts: 5,
        theme: 'dark',
        logo_url: '',
        primary_color: '#3b82f6',
        secondary_color: '#8b5cf6'
      };
    }
  }

  async updateSettings(settings: any): Promise<any> {
    try {
      const response = await api.put('/admin/settings', settings);
      return response.data;
    } catch (error: any) {
      console.error('Failed to update settings:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async getProducts(params?: {
    page?: number;
    limit?: number;
    search?: string;
    category?: string;
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }): Promise<{ products: any[]; total: number; totalPages: number; meta?: any }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit; // Laravel expects 'per_page', not 'limit'
      if (params?.search) laravelParams.search = params.search;
      if (params?.category && params.category !== '') {
        // Convert category name to category_id by fetching categories first
        try {
          const categoriesResponse = await this.getAllCategories();
          const categories = categoriesResponse.data || [];
          const matchedCategory = categories.find(cat => cat.name === params.category);
          if (matchedCategory) {
            laravelParams.category_id = parseInt(matchedCategory.id);
            console.log(`✅ Category mapping: "${params.category}" → ID ${laravelParams.category_id}`);
          } else {
            console.warn(`⚠️ Category "${params.category}" not found in database categories`);
          }
        } catch (error) {
          console.warn('Could not fetch categories for filtering, skipping category filter');
        }
      }
      if (params?.sortBy) {
        // Map frontend sort fields to Laravel fields
        let sortField = params.sortBy;
        if (sortField === 'stock') {
          sortField = 'stock_quantity'; // Laravel uses stock_quantity
        }
        laravelParams.sort_by = sortField;
      }
      if (params?.sortOrder) laravelParams.sort_direction = params.sortOrder;
      
      console.log('🔄 Fetching real products from Laravel API...', laravelParams);
      const response = await api.get('/admin/products', { params: laravelParams });
      console.log('✅ Real products data loaded:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Laravel admin products endpoint failed:', error);
      console.warn('🔄 Falling back to mock data for development');
      
      // Log detailed error information
      if (error.response) {
        console.error('API Response Error:', error.response.status, error.response.data);
        
        // Handle specific validation errors
        if (error.response.status === 422 && error.response.data?.errors) {
          console.group('🔍 Laravel Validation Errors:');
          Object.entries(error.response.data.errors).forEach(([field, messages]) => {
            console.error(`❌ ${field}:`, messages);
          });
          console.groupEnd();
        }
        
        // Handle authentication errors
        if (error.response.status === 401) {
          console.error('🔐 Authentication required - please login as admin');
        }
      } else if (error.request) {
        console.error('Network Error:', error.message);
      }
      // Return mock products that match Laravel backend structure
      const mockProducts = [
        {
          id: 1,
          name: 'Gaming Laptop RTX 4070',
          slug: 'gaming-laptop-rtx-4070',
          description: 'High-performance gaming laptop with RTX 4070 graphics',
          price: 1599.99,
          sale_price: 1399.99,
          stock_quantity: 15,
          category: { id: 1, name: 'Laptops' },
          brand: 'TechBrand',
          images: ['https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=400'],
          tags: ['gaming', 'laptop', 'rtx'],
          specifications: { CPU: 'Intel i7', RAM: '16GB', Storage: '512GB SSD' },
          is_active: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: 2,
          name: 'iPhone 15 Pro Max',
          slug: 'iphone-15-pro-max',
          description: 'Latest iPhone with titanium design and A17 Pro chip',
          price: 1199.99,
          sale_price: 1199.99,
          stock_quantity: 8,
          category: { id: 2, name: 'Smartphones' },
          brand: 'Apple',
          images: ['https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'],
          tags: ['smartphone', 'ios', 'premium'],
          specifications: { Screen: '6.7"', Storage: '256GB', Camera: '48MP' },
          is_active: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: 3,
          name: 'Wireless Gaming Mouse',
          slug: 'wireless-gaming-mouse',
          description: 'Professional wireless gaming mouse with RGB lighting',
          price: 79.99,
          sale_price: 69.99,
          stock_quantity: 25,
          category: { id: 3, name: 'Gaming' },
          brand: 'TechGear',
          images: ['https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400'],
          tags: ['gaming', 'mouse', 'wireless'],
          specifications: { DPI: '25600', Battery: '70 hours', Buttons: '8' },
          is_active: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: 4,
          name: 'Noise-Cancelling Headphones',
          slug: 'noise-cancelling-headphones',
          description: 'Premium wireless headphones with active noise cancellation',
          price: 299.99,
          sale_price: 249.99,
          stock_quantity: 0, // Out of stock for testing
          category: { id: 4, name: 'Audio' },
          brand: 'AudioPro',
          images: ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'],
          tags: ['audio', 'headphones', 'wireless'],
          specifications: { Battery: '30 hours', Driver: '40mm', Frequency: '20Hz-20kHz' },
          is_active: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        },
        {
          id: 5,
          name: 'USB-C Hub',
          slug: 'usb-c-hub',
          description: '7-in-1 USB-C hub with multiple ports for laptops',
          price: 49.99,
          sale_price: 39.99,
          stock_quantity: 5, // Low stock for testing
          category: { id: 5, name: 'Accessories' },
          brand: 'TechConnect',
          images: ['https://images.unsplash.com/photo-1625842268584-8f3296236761?w=400'],
          tags: ['usb-c', 'hub', 'accessories'],
          specifications: { Ports: '7', HDMI: '4K@60Hz', 'USB 3.0': '3 ports' },
          is_active: true,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
      ];
      
      // Apply search filter
      let filteredProducts = mockProducts;
      if (params?.search) {
        const searchTerm = params.search.toLowerCase();
        filteredProducts = filteredProducts.filter(p => 
          p.name.toLowerCase().includes(searchTerm) ||
          p.description.toLowerCase().includes(searchTerm) ||
          p.brand.toLowerCase().includes(searchTerm)
        );
      }
      
      // Apply category filter
      if (params?.category && params.category !== '') {
        filteredProducts = filteredProducts.filter(p => p.category.name === params.category);
      }
      
      // Apply sorting
      if (params?.sortBy) {
        filteredProducts.sort((a, b) => {
          let aValue: any, bValue: any;
          
          switch (params.sortBy) {
            case 'name':
              aValue = a.name.toLowerCase();
              bValue = b.name.toLowerCase();
              break;
            case 'price':
              aValue = a.sale_price || a.price;
              bValue = b.sale_price || b.price;
              break;
            case 'stock':
              aValue = a.stock_quantity || 0;
              bValue = b.stock_quantity || 0;
              break;
            case 'category':
              aValue = a.category.name.toLowerCase();
              bValue = b.category.name.toLowerCase();
              break;
            default:
              aValue = a.name.toLowerCase();
              bValue = b.name.toLowerCase();
          }
          
          if (aValue < bValue) return params.sortOrder === 'asc' ? -1 : 1;
          if (aValue > bValue) return params.sortOrder === 'asc' ? 1 : -1;
          return 0;
        });
      }
      
      // Apply pagination
      const page = params?.page || 1;
      const limit = params?.limit || 10;
      const startIndex = (page - 1) * limit;
      const paginatedProducts = filteredProducts.slice(startIndex, startIndex + limit);
      
      return {
        products: paginatedProducts,
        total: filteredProducts.length,
        totalPages: Math.ceil(filteredProducts.length / limit),
        meta: {
          current_page: page,
          last_page: Math.ceil(filteredProducts.length / limit),
          per_page: limit,
          total: filteredProducts.length,
        }
      };
    }
  }

  async createProduct(productData: any): Promise<any> {
    try {
      console.log('🔄 Creating product with data:', productData);
      
      // Dynamic category mapping - try to get from categories API first
      let categoryId = 1; // default fallback
      
      try {
        const categoriesResponse = await this.getAllCategories();
        const categories = categoriesResponse.data || [];
        const matchedCategory = categories.find(cat => cat.name === productData.category);
        if (matchedCategory) {
          categoryId = matchedCategory.id;
        } else {
          // Fallback to static mapping
          const categoryMapping = {
            'Laptops': 1,
            'Smartphones': 2,
            'Gaming': 3,
            'Audio': 4,
            'Accessories': 5
          };
          categoryId = categoryMapping[productData.category as keyof typeof categoryMapping] || 1;
        }
      } catch {
        // Use static mapping as fallback
        const categoryMapping = {
          'Laptops': 1,
          'Smartphones': 2,
          'Gaming': 3,
          'Audio': 4,
          'Accessories': 5
        };
        categoryId = categoryMapping[productData.category as keyof typeof categoryMapping] || 1;
      }
      
      // Transform data to match Laravel backend expectations
      const laravelData = {
        name: productData.name || '',
        description: productData.description || '',
        price: parseFloat(productData.price) || 0,
        sale_price: parseFloat(productData.originalPrice) || parseFloat(productData.price) || 0, // Laravel expects 'sale_price'
        category_id: categoryId, // Use dynamically resolved category ID
        brand: productData.brand || '',
        stock_quantity: parseInt(productData.stock) || 0,
        images: Array.isArray(productData.images) ? productData.images.filter((img: any) => img.trim()) : [productData.images].filter((img: any) => img && img.trim()), // Keep as array
        tags: Array.isArray(productData.tags) ? productData.tags : [],
        specifications: typeof productData.specifications === 'object' ? productData.specifications : {},
        is_active: productData.isActive ?? true,
        sku: productData.sku || `SKU-${Date.now()}`, // Generate SKU if not provided
      };
      
      console.log('🔄 Sending data to Laravel API:', laravelData);
      const response = await api.post('/admin/products', laravelData);
      console.log('✅ Product created successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to create product:', error);
      console.error('🔍 Error response:', error.response?.data);
      console.error('🔍 Error status:', error.response?.status);
      console.error('🔍 Validation errors:', error.response?.data?.errors);
      
      // If it's a network error or 404/500 (Laravel backend not running), provide a mock response
      if (error.code === 'ERR_NETWORK' || 
          error.message?.includes('Network Error') ||
          error.response?.status === 404 ||
          error.response?.status === 500) {
        console.warn('Laravel backend not available, creating mock product for testing');
        // Return a mock successful response for testing
        const mockProduct = {
          id: Math.random().toString(36).substr(2, 9),
          ...productData,
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        return mockProduct;
      }
      
      throw error;
    }
  }

  async updateProduct(productId: string, productData: any): Promise<any> {
    try {
      console.log('Updating product with data:', productData);
      const response = await api.put(`/admin/products/${productId}`, productData);
      console.log('Product updated successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Failed to update product:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async deleteProduct(productId: string): Promise<void> {
    await api.delete(`/admin/products/${productId}`);
  }

  async getCustomers(params?: {
    page?: number;
    limit?: number;
    search?: string;
  }): Promise<{ customers: any[]; total: number; totalPages: number }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit; // Laravel expects 'per_page', not 'limit'
      if (params?.search) laravelParams.search = params.search;
      
      const response = await api.get('/admin/customers', { params: laravelParams });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch customers:', error);
      // Return mock data as fallback
      return {
        customers: [
          {
            id: 1,
            firstName: 'John',
            lastName: 'Doe',
            email: 'john.doe@example.com',
            phone: '+1234567890',
            totalOrders: 5,
            totalSpent: 1250.00,
            lastOrderDate: '2024-01-15',
            status: 'active',
            membershipLevel: 'gold',
            createdAt: '2023-12-01'
          },
          {
            id: 2,
            firstName: 'Jane',
            lastName: 'Smith',
            email: 'jane.smith@example.com',
            phone: '+1234567891',
            totalOrders: 3,
            totalSpent: 750.00,
            lastOrderDate: '2024-01-10',
            status: 'active',
            membershipLevel: 'silver',
            createdAt: '2023-11-15'
          },
          {
            id: 3,
            firstName: 'Mike',
            lastName: 'Johnson',
            email: 'mike.johnson@example.com',
            phone: '+1234567892',
            totalOrders: 8,
            totalSpent: 2100.00,
            lastOrderDate: '2024-01-20',
            status: 'active',
            membershipLevel: 'platinum',
            createdAt: '2023-10-20'
          }
        ],
        total: 3,
        totalPages: 1
      };
    }
  }

  // Category Management Methods
  async getAllCategories(): Promise<{ data: any[] }> {
    // Check cache first
    if (this.categoriesCache && (Date.now() - this.cacheTimestamp) < this.CACHE_DURATION) {
      console.log('📋 Returning cached admin categories');
      return { data: this.categoriesCache };
    }
    
    try {
      const response = await api.get('/admin/categories/all');
      console.log('Categories API response:', response.data);
      
      let categories: any[] = [];
      // Handle different response formats from Laravel
      if (response.data.data) {
        categories = response.data.data; // Laravel paginated response format
      } else if (Array.isArray(response.data)) {
        categories = response.data; // Direct array response
      } else {
        categories = response.data?.categories || []; // Assume it's already in correct format
      }
      
      // Cache the results
      this.categoriesCache = categories;
      this.cacheTimestamp = Date.now();
      
      return { data: categories };
    } catch (error: any) {
      console.error('Failed to fetch categories:', error);
      console.error('Error details:', (error as any)?.response?.data);
      
      // Provide fallback mock data for development/testing
      console.warn('Using fallback categories data');
      return { 
        data: [
          {
            id: 1,
            name: 'Laptops',
            slug: 'laptops',
            description: 'High-performance laptops and notebooks',
            is_active: true,
            products_count: 25,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          },
          {
            id: 2,
            name: 'Smartphones',
            slug: 'smartphones',
            description: 'Latest smartphones and mobile devices',
            is_active: true,
            products_count: 18,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          },
          {
            id: 3,
            name: 'Gaming',
            slug: 'gaming',
            description: 'Gaming hardware and accessories',
            is_active: true,
            products_count: 12,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          }
        ]
      };
    }
  }

  async createCategory(categoryData: { name: string; description?: string; is_active?: boolean }): Promise<any> {
    try {
      console.log('Creating category with data:', categoryData);
      const response = await api.post('/admin/categories', categoryData);
      console.log('Category created successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Failed to create category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      console.error('Validation errors:', error.response?.data?.errors);
      
      // If it's a network error or Laravel backend not running, provide a mock response
      if (error.code === 'ERR_NETWORK' || 
          error.message?.includes('Network Error') ||
          error.response?.status === 404 ||
          error.response?.status === 500) {
        console.warn('Laravel backend not available, creating mock category for testing');
        // Return a mock successful response for testing
        const mockCategory = {
          id: Math.random().toString(36).substr(2, 9),
          name: categoryData.name,
          slug: categoryData.name.toLowerCase().replace(/\s+/g, '-'),
          description: categoryData.description || '',
          is_active: categoryData.is_active ?? true,
          products_count: 0,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        };
        return { category: mockCategory };
      }
      
      throw error;
    }
  }

  async updateCategory(categoryId: number, categoryData: { name?: string; description?: string; is_active?: boolean }): Promise<any> {
    try {
      console.log('Updating category:', categoryId, 'with data:', categoryData);
      const response = await api.put(`/admin/categories/${categoryId}`, categoryData);
      console.log('Category updated successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Failed to update category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async deleteCategory(categoryId: number): Promise<void> {
    try {
      console.log('Deleting category:', categoryId);
      await api.delete(`/admin/categories/${categoryId}`);
      console.log('Category deleted successfully');
    } catch (error: any) {
      console.error('Failed to delete category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async getCategories(): Promise<{ categories: string[] }> {
    try {
      const response = await api.get('/admin/products/categories');
      return response.data;
    } catch (error: any) {
      console.warn('Laravel categories endpoint not available, using fallback categories');
      // Return specific tech categories as requested
      return {
        categories: [
          'Laptops',
          'Smartphones',
          'Gaming',
          'Audio',
          'Accessories'
        ]
      };
    }
  }

}

export const adminService = new AdminService();