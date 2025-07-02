import api from './api';

interface DashboardStats {
  revenue: {
    thisMonth: number;
    lastMonth: number;
    change: number;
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
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  createdAt: string;
  items: any[];
}

export class AdminService {
  async getDashboardStats(): Promise<DashboardStats> {
    try {
      const response = await api.get('/admin/dashboard/stats');
      return response.data;
    } catch (error) {
      console.error('Failed to fetch dashboard stats:', error);
      // Return mock data for development
      return {
        revenue: {
          thisMonth: 125430,
          lastMonth: 98760,
          change: 27.2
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
        recentOrders: [],
        topProducts: []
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
      const response = await api.get('/admin/users', { params });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch users:', error);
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
      const response = await api.get('/admin/orders', { params });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch orders:', error);
      return { orders: [], total: 0, totalPages: 0 };
    }
  }

  async updateOrderStatus(orderId: string, status: string): Promise<AdminOrder> {
    const response = await api.patch(`/admin/orders/${orderId}/status`, { status });
    return response.data;
  }

  async getProducts(params?: {
    page?: number;
    limit?: number;
    search?: string;
    category?: string;
  }): Promise<{ products: any[]; total: number; totalPages: number }> {
    try {
      const response = await api.get('/admin/products', { params });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch admin products:', error);
      return { products: [], total: 0, totalPages: 0 };
    }
  }

  async createProduct(productData: any): Promise<any> {
    const response = await api.post('/admin/products', productData);
    return response.data;
  }

  async updateProduct(productId: string, productData: any): Promise<any> {
    const response = await api.put(`/admin/products/${productId}`, productData);
    return response.data;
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
      const response = await api.get('/admin/customers', { params });
      return response.data;
    } catch (error) {
      console.error('Failed to fetch customers:', error);
      return { customers: [], total: 0, totalPages: 0 };
    }
  }

  async getAnalytics(timeRange: string = '30d'): Promise<any> {
    try {
      const response = await api.get(`/admin/analytics?range=${timeRange}`);
      return response.data;
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
      return {
        totalRevenue: 0,
        totalOrders: 0,
        avgOrderValue: 0,
        topCategories: [],
        salesByDay: []
      };
    }
  }
}

export const adminService = new AdminService();