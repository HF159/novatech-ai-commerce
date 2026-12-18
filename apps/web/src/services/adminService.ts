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
      console.log('🔄 Fetching dashboard stats from Laravel API...');
      const response = await api.get('/admin/dashboard/stats');
      console.log('✅ Dashboard data loaded:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to fetch dashboard stats:', error);
      
      // Log the specific error for debugging
      if (error.response) {
        console.error('API Response Error:', error.response.status, error.response.data);
      } else if (error.request) {
        console.error('Network Error:', error.message);
      }
      
      throw error;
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
      
      console.log('🔧 ADMIN USERS: Trying multiple endpoints to get all users');
      
      let response;
      try {
        // Try /admin/users first
        console.log('Trying /admin/users...');
        response = await api.get('/admin/users', { params: laravelParams });
        console.log('✅ /admin/users worked');
      } catch (error) {
        console.log('❌ /admin/users failed, trying /users...');
        // Fallback to /users
        response = await api.get('/users', { params: laravelParams });
        console.log('✅ /users fallback worked');
      }
      
      console.log('Users API response:', response.data);
      console.log('Number of users returned:', response.data?.data?.length || 'unknown');
      console.log('Full user data:', JSON.stringify(response.data, null, 2));
      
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
      
      console.log('🔧 Fetching orders from /admin/orders endpoint with params:', laravelParams);
      const response = await api.get('/admin/orders', { params: laravelParams });
      console.log('✅ Orders fetched successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to fetch orders:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      
      // Re-throw the error instead of returning mock data
      throw error;
    }
  }

  async createCustomer(customerData: {
    name: string;
    email: string;
    phone?: string;
    password: string;
  }): Promise<any> {
    try {
      console.log('🔄 Creating customer:', customerData);
      
      // Transform data to match Laravel backend expectations
      const laravelData = {
        name: customerData.name,
        email: customerData.email,
        phone: customerData.phone || '',
        password: customerData.password,
        password_confirmation: customerData.password,
        role: 'user', // Always create as user role for customers
      };
      
      console.log('🔄 Sending data to Laravel API:', laravelData);
      const response = await api.post('/auth/register', laravelData);
      console.log('✅ Customer created successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to create customer:', error);
      console.error('Error response:', error.response?.data);
      console.error('Validation errors:', error.response?.data?.errors);
      
      throw error;
    }
  }

  async updateOrderStatus(orderId: string, status: string): Promise<AdminOrder> {
    try {
      console.log('🔄 Updating order status via admin endpoint:', { orderId, status });
      const response = await api.patch(`/admin/orders/${orderId}/status`, { status });
      return response.data;
    } catch (error: any) {
      console.error('Failed to update order status:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  // User Management Methods
  async createUser(userData: {
    firstName: string;
    lastName: string;
    email: string;
    password: string;
    role?: string;
  }): Promise<any> {
    try {
      console.log('🔄 Creating user:', userData);
      
      // Step 1: Create user via /auth/register (this will create with 'user' role)
      const laravelData = {
        name: `${userData.firstName} ${userData.lastName}`.trim(),
        email: userData.email,
        password: userData.password,
        password_confirmation: userData.password,
      };
      
      console.log('🔄 Step 1: Creating user via /auth/register:', laravelData);
      const registerResponse = await api.post('/auth/register', laravelData);
      console.log('✅ User registered successfully:', registerResponse.data);
      
      const createdUser = registerResponse.data.user;
      const targetRole = userData.role || 'user';
      
      // Step 2: If admin role is requested, update the user's role
      if (targetRole === 'admin' && createdUser.id) {
        console.log(`🔄 Step 2: Updating user ${createdUser.id} to admin role...`);
        
        try {
          // Try to update role via admin endpoint
          const updateData = { role: 'admin' };
          const updateResponse = await api.put(`/admin/users/${createdUser.id}`, updateData);
          console.log('✅ User role updated to admin successfully:', updateResponse.data);
          
          // Return the updated user data
          return {
            ...registerResponse.data,
            user: {
              ...createdUser,
              role: 'admin'
            }
          };
        } catch (roleUpdateError: any) {
          console.warn('⚠️ Could not update role via /admin/users, user created as regular user');
          console.warn('Role update error:', roleUpdateError.response?.data);
          // Still return the created user, even if role update failed
          return registerResponse.data;
        }
      }
      
      console.log('✅ User created with role:', targetRole);
      return registerResponse.data;
    } catch (error: any) {
      console.error('❌ Failed to create user:', error);
      console.error('Error response:', error.response?.data);
      console.error('Validation errors:', error.response?.data?.errors);
      throw error;
    }
  }

  async deleteUser(userId: string): Promise<any> {
    try {
      console.log('🔄 Deleting user:', userId);
      const response = await api.delete(`/admin/users/${userId}`);
      console.log('✅ User deleted:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('Failed to delete user:', error);
      throw error;
    }
  }

  // Customer Management Methods
  async updateCustomer(customerId: string, customerData: {
    name?: string;
    email?: string;
    phone?: string;
    password?: string;
    email_verified_at?: string | null;
  }): Promise<any> {
    try {
      console.log('🔄 Updating customer:', customerId, customerData);
      
      // Transform data to match Laravel backend expectations
      const laravelData: any = {};
      if (customerData.name) laravelData.name = customerData.name;
      if (customerData.email) laravelData.email = customerData.email;
      if (customerData.phone) laravelData.phone = customerData.phone;
      if (customerData.password) {
        laravelData.password = customerData.password;
        laravelData.password_confirmation = customerData.password;
      }
      if (customerData.email_verified_at !== undefined) {
        laravelData.email_verified_at = customerData.email_verified_at;
      }

      console.log('🔄 Sending update data to Laravel API:', laravelData);
      const response = await api.put(`/admin/users/${customerId}`, laravelData);
      console.log('✅ Customer updated successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to update customer:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async deleteCustomer(customerId: string): Promise<any> {
    try {
      console.log('🔄 Deleting customer with ID:', customerId);
      const response = await api.delete(`/admin/users/${customerId}`);
      console.log('✅ Customer deleted successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to delete customer:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async getUserById(userId: string): Promise<AdminUser> {
    try {
      const response = await api.get(`/users/${userId}`);
      return response.data;
    } catch (error: any) {
      console.error('Failed to get user:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async toggleUserStatus(userId: string, status: 'active' | 'inactive'): Promise<AdminUser> {
    try {
      const response = await api.patch(`/users/${userId}/status`, { status });
      return response.data;
    } catch (error: any) {
      console.error('Failed to toggle user status:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async resetUserPassword(userId: string, newPassword: string): Promise<void> {
    try {
      await api.patch(`/users/${userId}/password`, { 
        password: newPassword,
        password_confirmation: newPassword
      });
    } catch (error: any) {
      console.error('Failed to reset user password:', error);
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
    status?: 'active' | 'inactive' | 'all';
  }): Promise<{ products: any[]; total: number; totalPages: number; meta?: any }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit; // Laravel expects 'per_page', not 'limit'
      if (params?.search) laravelParams.search = params.search;
      if (params?.status) laravelParams.status = params.status;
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
      
      console.log('🔄 Fetching products from Laravel API (admin view)...', laravelParams);
      const response = await api.get('/admin/products', { params: laravelParams });
      console.log('✅ Real products data loaded:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to fetch products:', error);
      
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
      
      throw error;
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
        short_description: productData.shortDescription || '',
        price: parseFloat(productData.price) || 0,
        sale_price: productData.salePrice ? parseFloat(productData.salePrice) : null,
        category_id: categoryId, // Use dynamically resolved category ID
        stock_quantity: parseInt(productData.stock) || 0,
        images: Array.isArray(productData.images) ? productData.images.filter((img: any) => img.trim()) : [productData.images].filter((img: any) => img && img.trim()), // Keep as array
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
      
      throw error;
    }
  }

  async updateProduct(productId: string, productData: any): Promise<any> {
    try {
      console.log('🔄 Updating product with data:', productData);
      
      // Dynamic category mapping - try to get from categories API first
      let categoryId = 1; // default fallback
      
      if (productData.category) {
        try {
          const categoriesResponse = await this.getAllCategories();
          const categories = categoriesResponse.data || [];
          const matchedCategory = categories.find(cat => cat.name === productData.category);
          if (matchedCategory) {
            categoryId = matchedCategory.id;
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
      }
      
      // Transform data to match Laravel backend expectations
      const laravelData = {
        name: productData.name || '',
        description: productData.description || '',
        short_description: productData.shortDescription || '',
        price: parseFloat(productData.price) || 0,
        sale_price: productData.salePrice ? parseFloat(productData.salePrice) : null,
        category_id: categoryId,
        stock_quantity: parseInt(productData.stock) || 0,
        images: Array.isArray(productData.images) ? productData.images.filter((img: any) => img.trim()) : [productData.images].filter((img: any) => img && img.trim()),
        is_active: productData.isActive ?? true,
        sku: productData.sku || `SKU-${Date.now()}`,
      };
      
      console.log('🔄 Sending update data to Laravel API:', laravelData);
      const response = await api.put(`/admin/products/${productId}`, laravelData);
      console.log('✅ Product updated successfully:', response.data);
      return response.data;
    } catch (error: any) {
      console.error('❌ Failed to update product:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async deleteProduct(productId: string): Promise<void> {
    try {
      console.log('🔄 Deleting product with ID:', productId);
      await api.delete(`/admin/products/${productId}`);
      console.log('✅ Product deleted successfully');
    } catch (error: any) {
      console.error('❌ Failed to delete product:', error);
      console.error('Error response:', error.response?.data);
      throw error;
    }
  }

  async getCustomers(params?: {
    page?: number;
    limit?: number;
    search?: string;
    status?: 'active' | 'inactive' | 'all';
    sortBy?: string;
    sortOrder?: 'asc' | 'desc';
  }): Promise<{ customers: any[]; total: number; totalPages: number }> {
    try {
      // Transform frontend parameters to Laravel expected parameters
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.limit = params.limit; // Use limit for the customers endpoint
      if (params?.search) laravelParams.search = params.search;
      if (params?.status) laravelParams.status = params.status;
      if (params?.sortBy) laravelParams.sort_by = params.sortBy;
      if (params?.sortOrder) laravelParams.sort_order = params.sortOrder;
      
      console.log('🔄 Fetching customers from /admin/customers with params:', laravelParams);
      const response = await api.get('/admin/customers', { params: laravelParams });
      console.log('✅ Customers response:', response.data);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch customers:', error);
      throw error;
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
      const response = await api.get('/admin/categories');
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
      throw error;
    }
  }

  async getCategories(params?: {
    page?: number;
    limit?: number;
    search?: string;
    status?: 'active' | 'inactive' | 'all';
    parent_id?: number | null;
  }): Promise<{ categories: any[]; total: number; totalPages: number }> {
    try {
      const laravelParams: any = {};
      
      if (params?.page) laravelParams.page = params.page;
      if (params?.limit) laravelParams.per_page = params.limit;
      if (params?.search) laravelParams.search = params.search;
      if (params?.status) laravelParams.status = params.status;
      if (params?.parent_id !== undefined) laravelParams.parent_id = params.parent_id;
      
      console.log('Fetching categories with params:', laravelParams);
      const response = await api.get('/admin/categories', { params: laravelParams });
      
      // Handle Laravel paginated response
      if (response.data.data && response.data.meta) {
        return {
          categories: response.data.data,
          total: response.data.meta.total,
          totalPages: response.data.meta.last_page
        };
      }
      
      // Fallback format
      return {
        categories: Array.isArray(response.data) ? response.data : [],
        total: Array.isArray(response.data) ? response.data.length : 0,
        totalPages: 1
      };
    } catch (error: any) {
      console.error('Failed to fetch categories:', error);
      console.error('Error details:', error.response?.data);
      throw error;
    }
  }

  async createCategory(categoryData: { name: string; description?: string; is_active?: boolean; parent_id?: number }): Promise<any> {
    try {
      console.log('Creating category with data:', categoryData);
      const response = await api.post('/admin/categories', categoryData);
      console.log('Category created successfully:', response.data);
      
      // Clear cache after successful creation
      this.categoriesCache = null;
      
      return response.data;
    } catch (error: any) {
      console.error('Failed to create category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      console.error('Validation errors:', error.response?.data?.errors);
      
      throw error;
    }
  }

  async updateCategory(categoryId: number, categoryData: { name?: string; description?: string; is_active?: boolean; parent_id?: number }): Promise<any> {
    try {
      console.log('Updating category:', categoryId, 'with data:', categoryData);
      const response = await api.put(`/admin/categories/${categoryId}`, categoryData);
      console.log('Category updated successfully:', response.data);
      
      // Clear cache after successful update
      this.categoriesCache = null;
      
      return response.data;
    } catch (error: any) {
      console.error('Failed to update category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async deleteCategory(categoryId: number): Promise<any> {
    try {
      console.log('Deleting category:', categoryId);
      const response = await api.delete(`/admin/categories/${categoryId}`);
      console.log('Category deletion response:', response.data);
      
      // Clear cache after successful deletion
      this.categoriesCache = null;
      
      return response.data;
    } catch (error: any) {
      console.error('Failed to delete category:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      throw error;
    }
  }

  async getCategoryNames(): Promise<{ categories: string[] }> {
    try {
      const response = await api.get('/categories');
      return response.data;
    } catch (error: any) {
      console.error('Failed to fetch category names:', error);
      throw error;
    }
  }

}

export const adminService = new AdminService();