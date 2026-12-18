import { api } from './api';
import type { CartItem, Product } from '../types';

class CartService {
  async getCart(): Promise<CartItem[]> {
    try {
      console.log('🛒 cartService.getCart() called at', new Date().toLocaleTimeString());
      const response = await api.get('/cart');
      const items = (response.data.data || response.data.items || response.data).map(this.transformLaravelCartItem);
      console.log('🛒 cartService.getCart() returned', items.length, 'items');
      return items;
    } catch (error: any) {
      console.error('🛒 cartService.getCart() failed:', error);
      throw error;
    }
  }

  async getCartWithTotals(): Promise<{ items: CartItem[]; totals: any; coupon: any }> {
    try {
      console.log('🛒 cartService.getCartWithTotals() called at', new Date().toLocaleTimeString());
      const response = await api.get('/cart');
      const items = (response.data.items || response.data.data || response.data).map(this.transformLaravelCartItem);
      console.log('🛒 cartService.getCartWithTotals() returned', items.length, 'items');
      return {
        items,
        totals: response.data.totals || {},
        coupon: response.data.coupon || null
      };
    } catch (error: any) {
      console.error('🛒 cartService.getCartWithTotals() failed:', error);
      throw error;
    }
  }

  async addToCart(product: Product, quantity: number = 1): Promise<CartItem> {
    try {
      const response = await api.post('/cart', {
        product_id: product.id,
        quantity,
      });
      return this.transformLaravelCartItem(response.data.data || response.data.cart_item || response.data);
    } catch (error: any) {
      console.error('Failed to add to cart:', error);
      throw error;
    }
  }

  async updateQuantity(productId: string, quantity: number): Promise<CartItem> {
    try {
      // Find cart item ID - this would need to be stored or fetched
      const cart = await this.getCart();
      const cartItem = cart.find(item => item.product.id === productId);
      if (!cartItem) {
        throw new Error('Cart item not found');
      }
      
      const response = await api.put(`/cart/${cartItem.id || productId}`, { quantity });
      return this.transformLaravelCartItem(response.data.data || response.data.cart_item || response.data);
    } catch (error: any) {
      console.error('Failed to update cart quantity:', error);
      throw error;
    }
  }

  async removeFromCart(productId: string): Promise<void> {
    try {
      // Find cart item ID first
      const cart = await this.getCart();
      const cartItem = cart.find(item => item.product.id === productId);
      if (cartItem && cartItem.id) {
        await api.delete(`/cart/${cartItem.id}`);
      }
    } catch (error: any) {
      console.error('Failed to remove from cart:', error);
      throw error;
    }
  }

  async clearCart(): Promise<void> {
    try {
      await api.delete('/cart');
    } catch (error: any) {
      console.error('Failed to clear cart:', error);
      throw error;
    }
  }

  async syncCart(cartItems: CartItem[]): Promise<CartItem[]> {
    try {
      const response = await api.post('/cart/sync', { items: cartItems });
      return response.data.map(this.transformLaravelCartItem);
    } catch (error: any) {
      console.error('Failed to sync cart:', error);
      throw error;
    }
  }

  // Transform Laravel cart item to React types
  private transformLaravelCartItem = (laravelCartItem: any): CartItem => {
    return {
      id: laravelCartItem.id?.toString(),
      product: {
        id: laravelCartItem.product.id.toString(),
        name: laravelCartItem.product.name,
        slug: laravelCartItem.product.slug || '',
        description: laravelCartItem.product.description || '',
        price: parseFloat(laravelCartItem.product.price),
        salePrice: laravelCartItem.product.sale_price ? parseFloat(laravelCartItem.product.sale_price) : undefined,
        images: Array.isArray(laravelCartItem.product.images) ? laravelCartItem.product.images : ['/images/placeholder-product.jpg'],
        category: laravelCartItem.product.category?.name || 'Electronics',
        subcategory: laravelCartItem.product.category?.name || 'General',
        brand: laravelCartItem.product.brand || 'Unknown',
        stock: laravelCartItem.product.stock_quantity || 0,
        rating: laravelCartItem.product.average_rating || 4.0,
        reviewCount: laravelCartItem.product.reviews_count || 0,
        tags: laravelCartItem.product.tags || ['electronics'],
        specifications: laravelCartItem.product.specifications || {},
        sku: laravelCartItem.product.sku || '',
        createdAt: laravelCartItem.product.created_at,
        updatedAt: laravelCartItem.product.updated_at,
        onSale: !!laravelCartItem.product.sale_price,
        discount: laravelCartItem.product.discount_percentage || 0,
        shippingInfo: {
          freeShipping: true,
          estimatedDelivery: '2-3 business days',
        }
      },
      quantity: laravelCartItem.quantity,
      addedAt: laravelCartItem.created_at || new Date().toISOString(),
    };
  };

  // Utility methods
  getCartTotal(cartItems: CartItem[]): number {
    return cartItems.reduce((total, item) => {
      const price = item.product.salePrice || item.product.price;
      return total + (price * item.quantity);
    }, 0);
  }

  getCartItemCount(cartItems: CartItem[]): number {
    return cartItems.reduce((total, item) => total + item.quantity, 0);
  }

  isInCart(productId: string, cartItems: CartItem[]): boolean {
    return cartItems.some(item => item.product.id === productId);
  }
}

export const cartService = new CartService();