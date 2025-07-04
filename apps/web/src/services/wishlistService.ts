import { api } from './api';
import type { WishlistItem, Product, Wishlist } from '../types';

class WishlistService {
  async getWishlist(): Promise<Wishlist> {
    try {
      const response = await api.get('/wishlist');
      const data = response.data.data || response.data;
      return {
        items: data.map(this.transformLaravelWishlistItem),
        count: data.length,
        updatedAt: new Date().toISOString(),
      };
    } catch (error: any) {
      console.error('Failed to fetch wishlist:', error);
      throw error;
    }
  }

  async addToWishlist(product: Product): Promise<WishlistItem> {
    try {
      const response = await api.post('/wishlist', {
        product_id: product.id,
      });
      return this.transformLaravelWishlistItem(response.data.data || response.data);
    } catch (error: any) {
      console.error('Failed to add to wishlist:', error);
      throw error;
    }
  }

  async removeFromWishlist(productId: string): Promise<void> {
    try {
      await api.delete(`/wishlist/product/${productId}`);
    } catch (error: any) {
      console.error('Failed to remove from wishlist:', error);
      throw error;
    }
  }

  async clearWishlist(): Promise<void> {
    try {
      await api.delete('/wishlist');
    } catch (error: any) {
      console.error('Failed to clear wishlist:', error);
      throw error;
    }
  }

  async moveToCart(productId: string): Promise<void> {
    try {
      const wishlist = await this.getWishlist();
      const item = wishlist.items.find(item => item.product.id === productId);
      if (item && item.id) {
        await api.post(`/wishlist/${item.id}/move-to-cart`);
      }
    } catch (error: any) {
      console.error('Failed to move to cart:', error);
      throw error;
    }
  }

  // Transform Laravel wishlist item to React types
  private transformLaravelWishlistItem = (laravelWishlistItem: any): WishlistItem => {
    return {
      id: laravelWishlistItem.id?.toString(),
      product: {
        id: laravelWishlistItem.product.id.toString(),
        name: laravelWishlistItem.product.name,
        description: laravelWishlistItem.product.description || '',
        price: parseFloat(laravelWishlistItem.product.price),
        salePrice: laravelWishlistItem.product.sale_price ? parseFloat(laravelWishlistItem.product.sale_price) : undefined,
        images: Array.isArray(laravelWishlistItem.product.images) ? laravelWishlistItem.product.images : ['/images/placeholder-product.jpg'],
        category: laravelWishlistItem.product.category?.name || 'Electronics',
        subcategory: laravelWishlistItem.product.category?.name || 'General',
        brand: laravelWishlistItem.product.brand || 'Unknown',
        stock: laravelWishlistItem.product.stock_quantity || 0,
        rating: laravelWishlistItem.product.average_rating || 4.0,
        reviewCount: laravelWishlistItem.product.reviews_count || 0,
        tags: laravelWishlistItem.product.tags || ['electronics'],
        specifications: laravelWishlistItem.product.specifications || {},
        sku: laravelWishlistItem.product.sku || '',
        createdAt: laravelWishlistItem.product.created_at,
        updatedAt: laravelWishlistItem.product.updated_at,
        featured: laravelWishlistItem.product.featured || false,
        onSale: !!laravelWishlistItem.product.sale_price,
        discount: laravelWishlistItem.product.discount_percentage || 0,
        shippingInfo: {
          freeShipping: true,
          estimatedDelivery: '2-3 business days',
        }
      },
      addedAt: laravelWishlistItem.created_at || new Date().toISOString(),
    };
  };

  // Utility methods
  isInWishlist(productId: string, wishlistItems: WishlistItem[]): boolean {
    return wishlistItems.some(item => item.product.id === productId);
  }

  getWishlistCount(wishlistItems: WishlistItem[]): number {
    return wishlistItems.length;
  }
}

export const wishlistService = new WishlistService();