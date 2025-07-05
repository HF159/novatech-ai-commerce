export interface Product {
  id: string;
  name: string;
  slug: string;
  description: string;
  price: number;
  originalPrice?: number;
  salePrice?: number;
  images: string[];
  category: string;
  subcategory?: string;
  brand: string;
  stock: number;
  rating: number;
  reviewCount: number;
  tags?: string[];
  specifications?: { [key: string]: string };
  sku: string;
  createdAt: string;
  updatedAt: string;
  onSale?: boolean;
  discount?: number;
  isActive?: boolean;
  shippingInfo?: {
    freeShipping?: boolean;
    estimatedDelivery?: string;
  };
  // Dashboard stats (optional - for admin dashboard)
  sales?: number;
  revenue?: number;
}

export interface CartItem {
  id?: string;
  product: Product;
  quantity: number;
  selectedVariant?: string;
  addedAt: string;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description?: string;
  image?: string;
  parentId?: string;
  level: number;
  productCount: number;
  isActive: boolean;
  sortOrder: number;
}

export interface Deal {
  id: string;
  title: string;
  description: string;
  type: 'flash' | 'daily' | 'weekly' | 'seasonal';
  productId: string;
  product?: Product;
  originalPrice: number;
  dealPrice: number;
  discount: number;
  startDate: string;
  endDate: string;
  isActive: boolean;
  maxQuantity?: number;
  usedQuantity?: number;
  image?: string;
}

export interface ProductFilter {
  category?: string;
  subcategory?: string;
  brand?: string;
  minPrice?: number;
  maxPrice?: number;
  rating?: number;
  inStock?: boolean;
  tags?: string[];
  sortBy?: 'price' | 'rating' | 'name' | 'newest' | 'bestseller' | 'price-low' | 'price-high';
  sortOrder?: 'asc' | 'desc';
  freeShipping?: boolean;
  onSale?: boolean;
  newArrival?: boolean;
}

export interface ProductSearchParams {
  query?: string;
  filter?: ProductFilter;
  page?: number;
  limit?: number;
  sort?: 'price' | 'rating' | 'name' | 'newest' | 'bestseller';
  sortOrder?: 'asc' | 'desc';
}

export interface ProductResponse {
  products: Product[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPrevPage: boolean;
}