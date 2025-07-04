import { api } from './api';
import type { Product, ProductResponse, ProductSearchParams, Category, ApiError } from '../types';

class ProductService {
  // Cache for category mapping
  private categoryMappingCache: { [name: string]: number } | null = null;
  
  // Method to clear category cache
  clearCategoryCache() {
    this.categoryMappingCache = null;
    console.log('🗑️ Category cache cleared');
  }

  // Method to force refresh category mapping
  async refreshCategoryMapping() {
    this.clearCategoryCache();
    const mapping = await this.getCategoryMapping();
    console.log('🔄 Category mapping refreshed:', mapping);
    return mapping;
  }

  // Generate category name variations for better mapping
  private generateCategoryVariations(categoryName: string): string[] {
    const variations: string[] = [];
    
    // Common variations based on active categories only (1-5)
    const variationMap: { [key: string]: string[] } = {
      'laptops': ['laptop'],
      'smartphones': ['smartphone', 'mobile', 'phone', 'phones'],
      'gaming': ['game', 'games', 'console', 'consoles'],
      'audio': ['headphones', 'speakers', 'sound'],
      'accessories': ['accessory', 'tablet', 'tablets', 'smartwatch', 'watch', 'watches', 'camera', 'cameras', 'photography']
    };
    
    if (variationMap[categoryName]) {
      variations.push(...variationMap[categoryName]);
    }
    
    return variations;
  }

  // Get category name to ID mapping
  private async getCategoryMapping(): Promise<{ [name: string]: number }> {
    if (this.categoryMappingCache) {
      return this.categoryMappingCache;
    }

    try {
      console.log('Fetching categories from API...');
      const categories = await this.getCategories();
      console.log('Categories received:', categories);
      
      const mapping: { [name: string]: number } = {};
      
      categories.forEach(category => {
        const categoryId = parseInt(category.id);
        const categoryName = category.name.toLowerCase();
        const categorySlug = category.slug?.toLowerCase();
        
        // Map main category name
        mapping[categoryName] = categoryId;
        
        // Map slug if available
        if (categorySlug && categorySlug !== categoryName) {
          mapping[categorySlug] = categoryId;
        }
        
        // Add singular/plural variations for common categories
        const variations = this.generateCategoryVariations(categoryName);
        variations.forEach(variation => {
          mapping[variation] = categoryId;
        });
      });
      
      console.log('Category mapping created:', mapping);
      this.categoryMappingCache = mapping;
      return mapping;
    } catch (error) {
      console.error('Failed to fetch category mapping from API:', error);
      console.warn('Using fallback category mapping');
      
      // Comprehensive fallback mapping based on active categories only (1-5)
      const fallbackMapping = {
        // Primary categories (exact match with SimpleCategorySeeder)
        'laptops': 1,
        'smartphones': 2, 
        'gaming': 3,
        'audio': 4,
        'accessories': 5,
        
        // Alternative mappings and aliases for active categories
        'laptop': 1,
        'smartphone': 2,
        'mobile': 2,
        'phone': 2,
        'phones': 2,
        'game': 3,
        'games': 3,
        'console': 3,
        'consoles': 3,
        'headphones': 4,
        'speakers': 4,
        'sound': 4,
        'accessory': 5,
        
        // Map previously unused categories to accessories
        'tablet': 5,        // Tablets → Accessories
        'tablets': 5,       // Tablets → Accessories
        'smartwatch': 5,    // Smart Watches → Accessories
        'watch': 5,         // Watches → Accessories
        'watches': 5,       // Watches → Accessories
        'camera': 5,        // Cameras → Accessories
        'cameras': 5,       // Cameras → Accessories
        'photography': 5,   // Photography → Accessories
        
        // Generic fallbacks
        'electronics': 1,
        'tech': 1,
        'technology': 1
      };
      
      console.log('Fallback mapping:', fallbackMapping);
      return fallbackMapping;
    }
  }

  async getProducts(params?: ProductSearchParams): Promise<ProductResponse> {
    try {
      // Build query parameters for Laravel API
      const queryParams: any = {};
      
      if (params?.page) queryParams.page = params.page;
      if (params?.limit) queryParams.per_page = params.limit;
      if (params?.query) queryParams.search = params.query;
      
      // Handle category filtering with proper ID mapping
      if (params?.filter?.category) {
        const categoryMapping = await this.getCategoryMapping();
        const categoryKey = params.filter.category.toLowerCase();
        const categoryId = categoryMapping[categoryKey];
        
        if (categoryId) {
          queryParams.category_id = categoryId;
          console.log(`✅ Successfully mapped category '${params.filter.category}' to ID: ${categoryId}`);
        } else {
          console.error(`❌ Category '${params.filter.category}' not found in mapping`);
          console.log('🔍 Available categories:', Object.keys(categoryMapping).sort());
          console.log('🔧 Requested category (lowercase):', categoryKey);
          
          // Check if it's one of the main 5 active categories we support
          const mainCategories = ['laptops', 'smartphones', 'gaming', 'audio', 'accessories'];
          if (mainCategories.includes(categoryKey)) {
            console.error(`🚨 CRITICAL: Main category '${categoryKey}' should be available but is missing from mapping!`);
          }
          
          // Don't include category_id in query if mapping fails
          // This will allow the API call to proceed without category filtering
        }
      }
      
      if (params?.filter?.minPrice) queryParams.min_price = params.filter.minPrice;
      if (params?.filter?.maxPrice) queryParams.max_price = params.filter.maxPrice;
      if (params?.filter?.inStock) queryParams.in_stock = params.filter.inStock;
      if (params?.sort) {
        // Map React sort format to Laravel format
        switch (params.sort) {
          case 'price':
            queryParams.sort_by = 'price';
            queryParams.sort_direction = params.sortOrder || 'asc';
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
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch products',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch products:', apiError);
      throw apiError;
    }
  }

  async getProductById(slug: string): Promise<Product> {
    try {
      const response = await api.get(`/products/${slug}`);
      return this.transformLaravelProduct(response.data.data || response.data);
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch product',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch product:', apiError);
      throw apiError;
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
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Product search failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Product search failed:', apiError);
      throw apiError;
    }
  }

  async getFeaturedProducts(): Promise<Product[]> {
    try {
      const response = await api.get('/products/featured');
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: unknown) {
      console.warn('Laravel featured products endpoint not available, using mock data');
      // Return mock featured products for development
      return [
        {
          id: '1',
          name: 'Gaming Laptop RTX 4070',
          slug: 'gaming-laptop-rtx-4070',
          description: 'High-performance gaming laptop with RTX 4070 graphics card',
          price: 1599.99,
          salePrice: 1399.99,
          images: ['https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=400'],
          category: 'Laptops',
          subcategory: 'Gaming',
          brand: 'TechBrand',
          stock: 15,
          rating: 4.5,
          reviewCount: 128,
          tags: ['gaming', 'laptop', 'rtx'],
          specifications: { CPU: 'Intel i7', RAM: '16GB', Storage: '512GB SSD' },
          sku: 'TECH-LAPTOP-001',
          createdAt: '2025-01-01T00:00:00Z',
          updatedAt: '2025-01-01T00:00:00Z',
          featured: true,
          onSale: true,
          discount: 12.5,
          shippingInfo: { freeShipping: true, estimatedDelivery: '2-3 business days' }
        },
        {
          id: '2',
          name: 'iPhone 15 Pro Max',
          slug: 'iphone-15-pro-max',
          description: 'Latest iPhone with titanium design and A17 Pro chip',
          price: 1199.99,
          images: ['https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'],
          category: 'Smartphones',
          subcategory: 'Premium',
          brand: 'Apple',
          stock: 8,
          rating: 4.8,
          reviewCount: 256,
          tags: ['smartphone', 'ios', 'premium'],
          specifications: { Screen: '6.7"', Storage: '256GB', Camera: '48MP' },
          sku: 'APPLE-IPHONE-001',
          createdAt: '2025-01-01T00:00:00Z',
          updatedAt: '2025-01-01T00:00:00Z',
          featured: true,
          onSale: false,
          discount: 0,
          shippingInfo: { freeShipping: true, estimatedDelivery: '1-2 business days' }
        }
      ];
    }
  }

  async getCategories(): Promise<Category[]> {
    try {
      // Include empty categories and use flat hierarchy for better mapping
      const response = await api.get('/categories', {
        params: {
          hierarchy: false,
          include_empty: true
        }
      });
      console.log('Categories API response:', response.data);
      return (response.data.data || response.data).map(this.transformLaravelCategory);
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch categories',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch categories:', apiError);
      throw apiError;
    }
  }

  async getBestSellers(): Promise<Product[]> {
    try {
      // Laravel doesn't have bestsellers endpoint, use featured instead
      const response = await api.get('/products/featured');
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch best sellers',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch best sellers:', apiError);
      throw apiError;
    }
  }

  async getRelatedProducts(productId: string): Promise<Product[]> {
    try {
      const response = await api.get(`/products/${productId}/related`);
      return (response.data.data || response.data).map(this.transformLaravelProduct);
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch related products',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch related products:', apiError);
      throw apiError;
    }
  }

  // Transform Laravel product data to React types
  private transformLaravelProduct = (laravelProduct: any): Product => {
    return {
      id: laravelProduct.id.toString(),
      name: laravelProduct.name,
      slug: laravelProduct.slug || '',
      description: laravelProduct.description || laravelProduct.short_description || '',
      price: parseFloat(laravelProduct.price),
      salePrice: laravelProduct.sale_price ? parseFloat(laravelProduct.sale_price) : undefined,
      images: Array.isArray(laravelProduct.images) ? 
        laravelProduct.images.map(img => img.includes('via.placeholder.com') ? 
          'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=400&fit=crop' : img
        ) : 
        [laravelProduct.main_image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=400&fit=crop'],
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

// Add to global scope for debugging
if (typeof window !== 'undefined') {
  (window as any).productService = productService;
}