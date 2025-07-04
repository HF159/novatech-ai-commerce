import type { Product } from './product';

export interface WishlistItem {
  id?: string;
  product: Product;
  addedAt: string;
}

export interface Wishlist {
  items: WishlistItem[];
  count: number;
  updatedAt: string;
}