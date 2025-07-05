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
      console.log('Adding to wishlist:', { product_id: product.id });
      const response = await api.post('/wishlist', {
        product_id: product.id,
      });
      console.log('Wishlist API response:', response.data);
      
      // Handle different response structures from Laravel
      let wishlistData;
      if (response.data.wishlist_item) {
        // Laravel returns: {message: '...', wishlist_item: {...}}
        wishlistData = response.data.wishlist_item;
      } else if (response.data.data) {
        // Laravel returns: {data: {...}}
        wishlistData = response.data.data;
      } else {
        // Direct wishlist item data
        wishlistData = response.data;
      }
      
      if (!wishlistData) {
        throw new Error('No wishlist data returned from API');
      }
      
      console.log('Processing wishlist data:', wishlistData);
      return this.transformLaravelWishlistItem(wishlistData);
    } catch (error: any) {
      const errorMessage = error?.response?.data?.message || error.message;
      
      // Handle "already in wishlist" case gracefully
      if (errorMessage?.includes('already in your wishlist')) {
        console.warn('Product already in wishlist, treating as success');
        // Return a fallback item to indicate it's in the wishlist
        const fallbackWishlistItem: WishlistItem = {
          id: `existing-${product.id}`,
          product: product,
          addedAt: new Date().toISOString()
        };
        return fallbackWishlistItem;
      }
      
      console.error('Failed to add to wishlist:', error);
      console.error('Error details:', error?.response?.data);
      
      // For other errors, still throw
      throw new Error(`Wishlist API failed: ${errorMessage}`);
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
    if (!laravelWishlistItem) {
      console.error('Wishlist item data is missing:', laravelWishlistItem);
      throw new Error('Wishlist item data is missing');
    }
    
    if (!laravelWishlistItem.product) {
      console.error('Product data is missing from wishlist item:', laravelWishlistItem);
      console.error('Available keys:', Object.keys(laravelWishlistItem));
      throw new Error('Product data is missing from wishlist item');
    }
    
    return {
      id: laravelWishlistItem.id?.toString(),
      product: {
        id: laravelWishlistItem.product.id?.toString() || '0',
        name: laravelWishlistItem.product.name,
        slug: laravelWishlistItem.product.slug || '',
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