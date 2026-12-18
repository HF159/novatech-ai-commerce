export interface OrderAddress {
  firstName?: string;
  lastName?: string;
  street?: string;
  address?: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
  isDefault?: boolean;
}

export interface OrderItem {
  productId: string;
  productName: string;
  productImage: string;
  quantity: number;
  price: number;
  total: number;
  // For AdminOrders component compatibility
  name?: string;
  image?: string;
}

export interface Order {
  id: string;
  userId: string;
  customerEmail?: string;
  items: OrderItem[];
  subtotal: number;
  tax: number;
  shipping: number;
  total: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  paymentStatus: 'pending' | 'cash_on_delivery' | 'paid' | 'failed' | 'refunded';
  paymentMethod: string;
  shippingAddress: OrderAddress;
  billingAddress: OrderAddress;
  trackingNumber?: string;
  createdAt: string;
  updatedAt: string;
}