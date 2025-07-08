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
      const categories = await this.getCategories();
      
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
      
      // Only add price filters if they are valid numbers
      if (params?.filter?.minPrice && params.filter.minPrice > 0) {
        queryParams.min_price = params.filter.minPrice;
      }
      if (params?.filter?.maxPrice && params.filter.maxPrice > 0) {
        queryParams.max_price = params.filter.maxPrice;
      }
      // Only add in_stock filter if explicitly set to true
      if (params?.filter?.inStock === true) {
        queryParams.in_stock = true;
      }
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
      console.error('Error details:', (error as any)?.response?.data);
      
      // Return mock data for development when API fails
      console.warn('Returning mock product data due to API failure');
      return this.getMockProductResponse();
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

  async searchProducts(params: ProductSearchParams, signal?: AbortSignal): Promise<ProductResponse> {
    try {
      const response = await api.get('/products/search', { 
        params: { 
          q: params.query,
          ...params.filter 
        },
        signal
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
      // Don't throw error for aborted requests
      if ((error as any)?.name === 'AbortError' || (error as any)?.code === 'ERR_CANCELED') {
        throw error; // Re-throw abort errors so they can be handled appropriately
      }
      
      const apiError: ApiError = {
        message: 'Product search failed',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Product search failed:', apiError);
      throw apiError;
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
      // Use regular products as best sellers
      const response = await api.get('/products', { params: { limit: 8, sort_by: 'created_at', sort_direction: 'desc' } });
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
        laravelProduct.images.map((img: string) => img.includes('via.placeholder.com') ? 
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

  // Mock product response for development when API fails
  private getMockProductResponse(): ProductResponse {
    const mockProducts: Product[] = [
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
        specifications: { 'CPU': 'Intel i7', 'RAM': '16GB', 'Storage': '512GB SSD' },
        sku: 'TECH-LAPTOP-001',
        createdAt: '2025-01-01T00:00:00Z',
        updatedAt: '2025-01-01T00:00:00Z',
        onSale: true,
        discount: 12.5,
        shippingInfo: { freeShipping: true, estimatedDelivery: '2-3 business days' }
      },
      {
        id: '2',
        name: 'Wireless Noise-Cancelling Headphones',
        slug: 'wireless-noise-cancelling-headphones',
        description: 'Premium wireless headphones with active noise cancellation',
        price: 299.99,
        images: ['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400'],
        category: 'Audio',
        subcategory: 'Headphones',
        brand: 'AudioMax',
        stock: 32,
        rating: 4.3,
        reviewCount: 89,
        tags: ['wireless', 'headphones', 'noise-cancelling'],
        specifications: { 'BatteryLife': '30 hours', 'Connectivity': 'Bluetooth 5.0', 'Weight': '250g' },
        sku: 'AUDIO-HEAD-001',
        createdAt: '2025-01-01T00:00:00Z',
        updatedAt: '2025-01-01T00:00:00Z',
        onSale: false,
        discount: 0,
        shippingInfo: { freeShipping: true, estimatedDelivery: '2-3 business days' }
      }
    ];

    return {
      products: mockProducts,
      total: mockProducts.length,
      page: 1,
      limit: 12,
      totalPages: 1,
      hasNextPage: false,
      hasPrevPage: false
    };
  }
}

export const productService = new ProductService();

// Add to global scope for debugging
if (typeof window !== 'undefined') {
  (window as any).productService = productService;
}