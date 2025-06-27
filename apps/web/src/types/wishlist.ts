import type { Product } from './product';

export interface WishlistItem {
  product: Product;
  addedAt: Date;
}

export interface Wishlist {
  items: WishlistItem[];
  count: number;
  updatedAt: Date;
}