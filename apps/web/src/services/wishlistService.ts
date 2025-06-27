import { api } from './api';
import type { WishlistItem, Product, Wishlist } from '../types';

class WishlistService {
  private readonly WISHLIST_STORAGE_KEY = 'wishlist';

  async getWishlist(): Promise<Wishlist> {
    try {
      const response = await api.get('/wishlist');
      return response.data;
    } catch (error) {
      // Fallback to localStorage
      return this.getWishlistFromStorage();
    }
  }

  async addToWishlist(product: Product): Promise<WishlistItem> {
    const wishlistItem: WishlistItem = {
      product,
      addedAt: new Date(),
    };

    try {
      const response = await api.post('/wishlist/items', {
        productId: product.id,
      });
      return response.data;
    } catch (error) {
      // Fallback to localStorage
      return this.addToWishlistStorage(wishlistItem);
    }
  }

  async removeFromWishlist(productId: string): Promise<void> {
    try {
      await api.delete(`/wishlist/items/${productId}`);
    } catch (error) {
      // Fallback to localStorage
      this.removeFromWishlistStorage(productId);
    }
  }

  async clearWishlist(): Promise<void> {
    try {
      await api.delete('/wishlist');
    } catch (error) {
      // Fallback to localStorage
      this.clearWishlistStorage();
    }
  }

  async moveToCart(productId: string): Promise<void> {
    try {
      await api.post(`/wishlist/items/${productId}/move-to-cart`);
    } catch (error) {
      // Handle the move operation manually
      const wishlist = this.getWishlistFromStorage();
      const item = wishlist.items.find(item => item.product.id === productId);
      if (item) {
        // Remove from wishlist
        this.removeFromWishlistStorage(productId);
        // Note: In a real implementation, you'd also add to cart here
        // This would require importing cartService, which could create circular dependencies
        // Better to handle this at the component level
      }
    }
  }

  // localStorage fallback methods
  private getWishlistFromStorage(): Wishlist {
    try {
      const wishlist = localStorage.getItem(this.WISHLIST_STORAGE_KEY);
      const items = wishlist ? JSON.parse(wishlist) : [];
      return {
        items,
        count: items.length,
        updatedAt: new Date(),
      };
    } catch (error) {
      console.error('Error parsing wishlist from localStorage:', error);
      return {
        items: [],
        count: 0,
        updatedAt: new Date(),
      };
    }
  }

  private saveWishlistToStorage(items: WishlistItem[]): void {
    try {
      localStorage.setItem(this.WISHLIST_STORAGE_KEY, JSON.stringify(items));
    } catch (error) {
      console.error('Error saving wishlist to localStorage:', error);
    }
  }

  private addToWishlistStorage(wishlistItem: WishlistItem): WishlistItem {
    const wishlist = this.getWishlistFromStorage();
    const exists = wishlist.items.find(
      item => item.product.id === wishlistItem.product.id
    );

    if (!exists) {
      wishlist.items.push(wishlistItem);
      this.saveWishlistToStorage(wishlist.items);
    }

    return wishlistItem;
  }

  private removeFromWishlistStorage(productId: string): void {
    const wishlist = this.getWishlistFromStorage();
    const filteredItems = wishlist.items.filter(
      item => item.product.id !== productId
    );
    this.saveWishlistToStorage(filteredItems);
  }

  private clearWishlistStorage(): void {
    localStorage.removeItem(this.WISHLIST_STORAGE_KEY);
  }

  // Utility methods
  isInWishlist(productId: string, wishlistItems: WishlistItem[]): boolean {
    return wishlistItems.some(item => item.product.id === productId);
  }

  getWishlistCount(wishlistItems: WishlistItem[]): number {
    return wishlistItems.length;
  }
}

export const wishlistService = new WishlistService();