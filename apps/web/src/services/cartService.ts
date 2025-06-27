import { api } from './api';
import type { CartItem, Product } from '../types';

class CartService {
  private readonly CART_STORAGE_KEY = 'cart';

  async getCart(): Promise<CartItem[]> {
    try {
      const response = await api.get('/cart');
      return response.data;
    } catch (error) {
      // Fallback to localStorage
      return this.getCartFromStorage();
    }
  }

  async addToCart(product: Product, quantity: number = 1): Promise<CartItem> {
    const cartItem: CartItem = {
      product,
      quantity,
      addedAt: new Date(),
    };

    try {
      const response = await api.post('/cart/items', {
        productId: product.id,
        quantity,
      });
      return response.data;
    } catch (error) {
      // Fallback to localStorage
      return this.addToCartStorage(cartItem);
    }
  }

  async updateQuantity(productId: string, quantity: number): Promise<CartItem> {
    try {
      const response = await api.put(`/cart/items/${productId}`, { quantity });
      return response.data;
    } catch (error) {
      // Fallback to localStorage
      return this.updateQuantityStorage(productId, quantity);
    }
  }

  async removeFromCart(productId: string): Promise<void> {
    try {
      await api.delete(`/cart/items/${productId}`);
    } catch (error) {
      // Fallback to localStorage
      this.removeFromCartStorage(productId);
    }
  }

  async clearCart(): Promise<void> {
    try {
      await api.delete('/cart');
    } catch (error) {
      // Fallback to localStorage
      this.clearCartStorage();
    }
  }

  async syncCart(cartItems: CartItem[]): Promise<CartItem[]> {
    try {
      const response = await api.post('/cart/sync', { items: cartItems });
      return response.data;
    } catch (error) {
      // If sync fails, return the local cart
      return cartItems;
    }
  }

  // localStorage fallback methods
  private getCartFromStorage(): CartItem[] {
    try {
      const cart = localStorage.getItem(this.CART_STORAGE_KEY);
      return cart ? JSON.parse(cart) : [];
    } catch (error) {
      console.error('Error parsing cart from localStorage:', error);
      return [];
    }
  }

  private saveCartToStorage(cartItems: CartItem[]): void {
    try {
      localStorage.setItem(this.CART_STORAGE_KEY, JSON.stringify(cartItems));
    } catch (error) {
      console.error('Error saving cart to localStorage:', error);
    }
  }

  private addToCartStorage(cartItem: CartItem): CartItem {
    const cart = this.getCartFromStorage();
    const existingItemIndex = cart.findIndex(
      item => item.product.id === cartItem.product.id
    );

    if (existingItemIndex > -1) {
      cart[existingItemIndex].quantity += cartItem.quantity;
    } else {
      cart.push(cartItem);
    }

    this.saveCartToStorage(cart);
    return cartItem;
  }

  private updateQuantityStorage(productId: string, quantity: number): CartItem {
    const cart = this.getCartFromStorage();
    const itemIndex = cart.findIndex(item => item.product.id === productId);

    if (itemIndex === -1) {
      throw new Error('Product not found in cart');
    }

    cart[itemIndex].quantity = quantity;
    this.saveCartToStorage(cart);
    return cart[itemIndex];
  }

  private removeFromCartStorage(productId: string): void {
    const cart = this.getCartFromStorage();
    const filteredCart = cart.filter(item => item.product.id !== productId);
    this.saveCartToStorage(filteredCart);
  }

  private clearCartStorage(): void {
    localStorage.removeItem(this.CART_STORAGE_KEY);
  }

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