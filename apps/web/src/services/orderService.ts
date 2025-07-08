import { api } from './api';
import type { Order, OrderItem, OrderAddress } from '../types/order';
import type { CartItem } from '../types';

export interface CreateOrderRequest {
  items: Array<{
    product_id: string;
    quantity: number;
    price: number;
    product_name: string;
    product_image?: string;
  }>;
  shipping_address: {
    firstName: string;
    lastName: string;
    email: string;
    phone: string;
    address: string;
    city: string;
    state: string;
    zipCode: string;
    country: string;
  };
  billing_address: {
    firstName: string;
    lastName: string;
    email: string;
    phone: string;
    address: string;
    city: string;
    state: string;
    zipCode: string;
    country: string;
  };
  payment_method: string;
  subtotal: number;
  shipping_cost: number;
  tax: number;
  total: number;
  notes?: string;
}

export interface OrderResponse {
  orders: Order[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPrevPage: boolean;
}

class OrderService {
  async createOrder(orderData: CreateOrderRequest): Promise<Order> {
    try {
      const response = await api.post('/orders', {
        items: orderData.items,
        shipping_address: {
          first_name: orderData.shipping_address.firstName,
          last_name: orderData.shipping_address.lastName,
          email: orderData.shipping_address.email,
          phone: orderData.shipping_address.phone,
          address: orderData.shipping_address.address,
          city: orderData.shipping_address.city,
          state: orderData.shipping_address.state,
          zip_code: orderData.shipping_address.zipCode,
          country: orderData.shipping_address.country,
        },
        billing_address: {
          first_name: orderData.billing_address.firstName,
          last_name: orderData.billing_address.lastName,
          email: orderData.billing_address.email,
          phone: orderData.billing_address.phone,
          address: orderData.billing_address.address,
          city: orderData.billing_address.city,
          state: orderData.billing_address.state,
          zip_code: orderData.billing_address.zipCode,
          country: orderData.billing_address.country,
        },
        payment_method: orderData.payment_method,
        subtotal: orderData.subtotal,
        shipping_cost: orderData.shipping_cost,
        tax: orderData.tax,
        total: orderData.total,
        notes: orderData.notes,
      });
      
      return this.transformLaravelOrder(response.data.data || response.data.order || response.data);
    } catch (error: any) {
      console.error('Failed to create order:', error);
      throw error;
    }
  }

  async getOrders(page: number = 1, limit: number = 10): Promise<OrderResponse> {
    try {
      const response = await api.get('/orders', {
        params: { page, per_page: limit }
      });

      return {
        orders: (response.data.data || response.data).map(this.transformLaravelOrder),
        total: response.data.meta?.total || response.data.length,
        page: response.data.meta?.current_page || 1,
        limit: response.data.meta?.per_page || 10,
        totalPages: response.data.meta?.last_page || 1,
        hasNextPage: response.data.meta ? response.data.meta.current_page < response.data.meta.last_page : false,
        hasPrevPage: response.data.meta ? response.data.meta.current_page > 1 : false,
      };
    } catch (error: any) {
      console.error('Failed to fetch orders:', error);
      throw error;
    }
  }

  async getOrderById(orderId: string): Promise<Order> {
    try {
      const response = await api.get(`/orders/${orderId}`);
      return this.transformLaravelOrder(response.data.data || response.data.order || response.data);
    } catch (error: any) {
      console.error('Failed to fetch order:', error);
      throw error;
    }
  }

  async updateOrderStatus(orderId: string, status: Order['status']): Promise<Order> {
    try {
      const response = await api.patch(`/orders/${orderId}/status`, { status });
      return this.transformLaravelOrder(response.data.data || response.data.order || response.data);
    } catch (error: any) {
      console.error('Failed to update order status:', error);
      throw error;
    }
  }

  async cancelOrder(orderId: string): Promise<Order> {
    try {
      const response = await api.post(`/orders/${orderId}/cancel`);
      return this.transformLaravelOrder(response.data.data || response.data.order || response.data);
    } catch (error: any) {
      console.error('Failed to cancel order:', error);
      throw error;
    }
  }

  async getOrdersByUserId(userId: string): Promise<Order[]> {
    try {
      const response = await api.get(`/users/${userId}/orders`);
      return response.data.map(this.transformLaravelOrder);
    } catch (error: any) {
      console.error('Failed to fetch user orders:', error);
      throw error;
    }
  }

  // Transform Laravel order data to React types
  private transformLaravelOrder = (laravelOrder: any): Order => {
    return {
      id: laravelOrder.id.toString(),
      userId: laravelOrder.user_id.toString(),
      customerEmail: laravelOrder.customer_email || laravelOrder.user?.email,
      items: (laravelOrder.order_items || laravelOrder.items || []).map((item: any): OrderItem => ({
        productId: item.product_id.toString(),
        productName: item.product_name || item.product?.name,
        productImage: item.product_image || item.product?.main_image || '/images/placeholder-product.jpg',
        quantity: item.quantity,
        price: parseFloat(item.price),
        total: parseFloat(item.total || (item.price * item.quantity)),
        name: item.product_name || item.product?.name,
        image: item.product_image || item.product?.main_image || '/images/placeholder-product.jpg',
      })),
      subtotal: parseFloat(laravelOrder.subtotal || laravelOrder.total_amount || '0'),
      tax: parseFloat(laravelOrder.tax || '0'),
      shipping: parseFloat(laravelOrder.shipping || '0'),
      total: parseFloat(laravelOrder.total_amount || laravelOrder.total),
      status: laravelOrder.status,
      paymentStatus: laravelOrder.payment_status || 'cash_on_delivery',
      paymentMethod: laravelOrder.payment_method || 'cash_on_delivery',
      shippingAddress: this.transformLaravelAddress(laravelOrder.shipping_address),
      billingAddress: this.transformLaravelAddress(laravelOrder.billing_address || laravelOrder.shipping_address),
      trackingNumber: laravelOrder.tracking_number,
      createdAt: laravelOrder.created_at,
      updatedAt: laravelOrder.updated_at,
    };
  };

  // Transform Laravel address to React types
  private transformLaravelAddress = (laravelAddress: any): OrderAddress => {
    return {
      firstName: laravelAddress.first_name,
      lastName: laravelAddress.last_name,
      street: laravelAddress.street,
      address: laravelAddress.address || laravelAddress.street,
      city: laravelAddress.city,
      state: laravelAddress.state,
      zipCode: laravelAddress.zip_code || laravelAddress.postal_code,
      country: laravelAddress.country,
      isDefault: laravelAddress.is_default,
    };
  };

  // Transform React address to Laravel format
  private transformAddressToLaravel = (address: OrderAddress) => {
    return {
      first_name: address.firstName,
      last_name: address.lastName,
      street: address.street || address.address,
      address: address.address || address.street,
      city: address.city,
      state: address.state,
      zip_code: address.zipCode,
      postal_code: address.zipCode,
      country: address.country,
      is_default: address.isDefault,
    };
  };

  // Utility methods
  calculateOrderTotal(items: CartItem[]): number {
    return items.reduce((total, item) => {
      const price = item.product.salePrice || item.product.price;
      return total + (price * item.quantity);
    }, 0);
  }

  getOrderStatusColor(status: Order['status']): string {
    switch (status) {
      case 'pending':
        return 'text-yellow-600';
      case 'processing':
        return 'text-blue-600';
      case 'shipped':
        return 'text-purple-600';
      case 'delivered':
        return 'text-green-600';
      case 'cancelled':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  }

  getPaymentStatusColor(status: Order['paymentStatus']): string {
    switch (status) {
      case 'pending':
        return 'text-yellow-600';
      case 'cash_on_delivery':
        return 'text-blue-600';
      case 'paid':
        return 'text-green-600';
      case 'failed':
        return 'text-red-600';
      case 'refunded':
        return 'text-gray-600';
      default:
        return 'text-gray-600';
    }
  }
}

export const orderService = new OrderService();