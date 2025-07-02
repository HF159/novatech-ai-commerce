import { api } from './api';
import type { Product, ProductResponse, ProductSearchParams, Category } from '../types';

class ProductService {
  async getProducts(params?: ProductSearchParams): Promise<ProductResponse> {
    try {
      // Build query parameters for Laravel API
      const queryParams: any = {};
      
      if (params?.page) queryParams.page = params.page;
      if (params?.limit) queryParams.per_page = params.limit;
      if (params?.query) queryParams.search = params.query;
      if (params?.filter?.category) queryParams.category_id = params.filter.category;
      if (params?.filter?.minPrice) queryParams.min_price = params.filter.minPrice;
      if (params?.filter?.maxPrice) queryParams.max_price = params.filter.maxPrice;
      if (params?.filter?.inStock) queryParams.in_stock = params.filter.inStock;
      if (params?.sort) {
        // Map React sort format to Laravel format
        switch (params.sort) {
          case 'price_asc':
            queryParams.sort_by = 'price';
            queryParams.sort_direction = 'asc';
            break;
          case 'price_desc':
            queryParams.sort_by = 'price';
            queryParams.sort_direction = 'desc';
            break;
          case 'rating':
            queryParams.sort_by = 'average_rating';
            queryParams.sort_direction = 'desc';
            break;
          case 'newest':
            queryParams.sort_by = 'created_at';
            queryParams.sort_direction = 'desc';
            break;
          case 'name':
            queryParams.sort_by = 'name';
            queryParams.sort_direction = 'asc';
            break;
        }
      }

      const response = await api.get('/products', { params: queryParams });
      
      // Transform Laravel response to match React types
      return {
        products: (response.data.data || response.data).map(this.transformLaravelProduct),
        total: response.data.meta?.total || response.data.length,
        page: response.data.meta?.current_page || 1,
        limit: response.data.meta?.per_page || 15,
        totalPages: response.data.meta?.last_page || 1,
        hasNextPage: response.data.meta ? response.data.meta.current_page < response.data.meta.last_page : false,
        hasPrevPage: response.data.meta ? response.data.meta.current_page > 1 : false
      };
    } catch (error: any) {
      console.error('Failed to fetch products:', error);
      throw error;
    }
  }

  async getProductById(id: string): Promise<Product> {
    try {
      const response = await api.get(`/products/${id}`);
      return this.transformLaravelProduct(response.data.data || response.data);
    } catch (error: any) {
      console.error('Failed to fetch product:', error);
      throw error;
    }
  }

  async searchProducts(params: ProductSearchParams): Promise<ProductResponse> {
    try {
      const response = await api.get('/products/search', { 
        params: { 
          q: params.query,
          ...params.filter 
        } 
      });
      
      return {
        products: (response.data.data || response.data).map(this.transformLaravelProduct),
        total: response.data.meta?.total || response.data.length,
        page: response.data.meta?.current_page || 1,
        limit: response.data.meta?.per_page || 15,
        totalPages: response.data.meta?.last_page || 1,
        hasNextPage: response.data.meta ? response.data.meta.current_page < response.data.meta.last_page : false,
        hasPrevPage: response.data.meta ? response.data.meta.current_page > 1 : false
      };
    } catch (error: any) {
      console.error('Product search failed:', error);
      throw error;
    }
  }

  async getFeaturedProducts(): Promise<Product[]> {
    try {
      const response = await api.get('/products/featured');
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: any) {
      console.error('Failed to fetch featured products:', error);
      throw error;
    }
  }

  async getCategories(): Promise<Category[]> {
    try {
      const response = await api.get('/categories');
      return (response.data.data || response.data).map(this.transformLaravelCategory);
    } catch (error: any) {
      console.error('Failed to fetch categories:', error);
      throw error;
    }
  }

  async getBestSellers(): Promise<Product[]> {
    try {
      // Laravel doesn't have bestsellers endpoint, use featured instead
      const response = await api.get('/products/featured');
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: any) {
      console.error('Failed to fetch best sellers:', error);
      throw error;
    }
  }

  async getRelatedProducts(productId: string): Promise<Product[]> {
    try {
      const response = await api.get(`/products/${productId}/related`);
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: any) {
      console.error('Failed to fetch related products:', error);
      throw error;
    }
  }

  // Transform Laravel product data to React types
  private transformLaravelProduct = (laravelProduct: any): Product => {
    return {
      id: laravelProduct.id.toString(),
      name: laravelProduct.name,
      description: laravelProduct.description || laravelProduct.short_description || '',
      price: parseFloat(laravelProduct.price),
      salePrice: laravelProduct.sale_price ? parseFloat(laravelProduct.sale_price) : undefined,
      images: Array.isArray(laravelProduct.images) ? laravelProduct.images : [laravelProduct.main_image || '/images/placeholder-product.jpg'],
      category: laravelProduct.category?.name || 'Electronics',
      subcategory: laravelProduct.category?.name || 'General',
      brand: laravelProduct.brand || 'Unknown',
      stock: laravelProduct.stock_quantity || 0,
      rating: laravelProduct.average_rating || 4.0,
      reviewCount: laravelProduct.reviews_count || 0,
      tags: laravelProduct.tags || ['electronics'],
      specifications: laravelProduct.specifications || {},
      sku: laravelProduct.sku || '',
      createdAt: laravelProduct.created_at,
      updatedAt: laravelProduct.updated_at,
      featured: laravelProduct.featured || false,
      onSale: !!laravelProduct.sale_price,
      discount: laravelProduct.discount_percentage || 0,
      shippingInfo: {
        freeShipping: true,
        estimatedDelivery: '2-3 business days',
      }
    };
  };

  // Transform Laravel category data to React types
  private transformLaravelCategory = (laravelCategory: any): Category => {
    return {
      id: laravelCategory.id.toString(),
      name: laravelCategory.name,
      slug: laravelCategory.slug,
      description: laravelCategory.description,
      parentId: laravelCategory.parent_id?.toString(),
      level: 1,
      productCount: laravelCategory.products_count || 0,
      isActive: laravelCategory.is_active !== false,
      sortOrder: 1,
    };
  };
}

export const productService = new ProductService();