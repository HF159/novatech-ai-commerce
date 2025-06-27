import { api } from './api';
import type { Product, ProductResponse, ProductSearchParams, Category } from '../types';
import { 
  getAllProducts, 
  getFeaturedProducts as getDummyFeaturedProducts, 
  getProductById as getDummyProductById, 
  getProductsByCategory,
  categories as dummyCategories 
} from '../data/dummyData';

// Use dummy data for development - easy to switch to real API later
const USE_DUMMY_DATA = true;

class ProductService {
  async getProducts(params?: ProductSearchParams): Promise<ProductResponse> {
    if (USE_DUMMY_DATA) {
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 500));
      
      let products = getAllProducts();
      
      // Apply filters if provided
      if (params?.filter?.category) {
        products = getProductsByCategory(params.filter.category);
      }
      
      if (params?.query) {
        const query = params.query.toLowerCase();
        products = products.filter(p => 
          p.name.toLowerCase().includes(query) ||
          p.description.toLowerCase().includes(query) ||
          p.tags?.some(tag => tag.toLowerCase().includes(query))
        );
      }
      
      if (params?.filter?.minPrice !== undefined || params?.filter?.maxPrice !== undefined) {
        products = products.filter(p => {
          const price = p.salePrice || p.price;
          return (!params.filter!.minPrice || price >= params.filter!.minPrice) &&
                 (!params.filter!.maxPrice || price <= params.filter!.maxPrice);
        });
      }
      
      if (params?.filter?.rating !== undefined) {
        products = products.filter(p => p.rating >= params.filter!.rating!);
      }
      
      if (params?.filter?.inStock) {
        products = products.filter(p => p.stock > 0);
      }
      
      // Apply sorting
      // TODO: implement sorting
      /*
      if (params?.sort) {
        switch (params.sort) {
          case 'price_asc':
            products.sort((a, b) => (a.salePrice || a.price) - (b.salePrice || b.price));
            break;
          case 'price_desc':
            products.sort((a, b) => (b.salePrice || b.price) - (a.salePrice || a.price));
            break;
          case 'rating':
            products.sort((a, b) => b.rating - a.rating);
            break;
          case 'newest':
            products.sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
            break;
          case 'name':
            products.sort((a, b) => a.name.localeCompare(b.name));
            break;
        }
      }
      */
      
      // Pagination
      const page = params?.page || 1;
      const limit = params?.limit || 12;
      const startIndex = (page - 1) * limit;
      const endIndex = startIndex + limit;
      
      return {
        products: products.slice(startIndex, endIndex),
        total: products.length,
        page,
        limit,
        totalPages: Math.ceil(products.length / limit),
        hasNextPage: endIndex < products.length,
        hasPrevPage: page > 1
      };
    }
    
    try {
      const response = await api.get('/products', { params });
      return response.data;
    } catch (error) {
      // Fallback to mock data
      return this.getMockProducts(params);
    }
  }

  async getProductById(id: string): Promise<Product> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 300));
      const product = getDummyProductById(id);
      if (!product) {
        throw new Error('Product not found');
      }
      return product;
    }
    
    try {
      const response = await api.get(`/products/${id}`);
      return response.data;
    } catch (error) {
      // Fallback to mock data
      return this.getMockProductById(id);
    }
  }

  async searchProducts(params: ProductSearchParams): Promise<ProductResponse> {
    return this.getProducts(params);
  }

  async getFeaturedProducts(): Promise<Product[]> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 400));
      return getDummyFeaturedProducts();
    }
    
    try {
      const response = await api.get('/products/featured');
      return response.data;
    } catch (error) {
      // Fallback to mock data
      return this.getMockFeaturedProducts();
    }
  }

  async getCategories(): Promise<Category[]> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 200));
      return dummyCategories.map(cat => ({
        ...cat,
        level: 1,
        productCount: Math.floor(Math.random() * 50) + 10,
        isActive: true,
        sortOrder: 1
      }));
    }
    
    try {
      const response = await api.get('/categories');
      return response.data;
    } catch (error) {
      // Fallback to mock data
      return this.getMockCategories();
    }
  }

  async getBestSellers(): Promise<Product[]> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 300));
      return getAllProducts()
        .sort((a, b) => b.reviewCount - a.reviewCount)
        .slice(0, 8);
    }
    
    try {
      const response = await api.get('/products/bestsellers');
      return response.data;
    } catch (error) {
      return this.getMockBestSellers();
    }
  }

  async getRelatedProducts(productId: string): Promise<Product[]> {
    if (USE_DUMMY_DATA) {
      await new Promise(resolve => setTimeout(resolve, 300));
      const product = getDummyProductById(productId);
      if (!product) return [];
      
      return getAllProducts()
        .filter(p => p.id !== productId && p.category === product.category)
        .slice(0, 4);
    }
    
    try {
      const response = await api.get(`/products/${productId}/related`);
      return response.data;
    } catch (error) {
      return this.getMockRelatedProducts(productId);
    }
  }

  // Mock data methods for development
  private getMockProducts(params?: ProductSearchParams): ProductResponse {
    const mockProducts: Product[] = [
      {
        id: '1',
        name: 'Wireless Bluetooth Headphones',
        description: 'Premium wireless headphones with noise cancellation',
        price: 199.99,
        salePrice: 149.99,
        images: ['/images/headphones-1.jpg', '/images/headphones-2.jpg'],
        category: 'Electronics',
        subcategory: 'Audio',
        brand: 'SoundMax',
        stock: 50,
        rating: 4.5,
        reviewCount: 128,
        tags: ['wireless', 'bluetooth', 'noise-cancellation'],
        specifications: {
          'Battery Life': '30 hours',
          'Driver Size': '40mm',
          'Frequency Response': '20Hz - 20kHz',
        },
        sku: 'WBH-001',
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        featured: true,
        onSale: true,
        discount: 25,
        shippingInfo: {
          freeShipping: true,
          estimatedDelivery: '2-3 business days',
        }
      },
      {
        id: '2',
        name: 'Smart Fitness Watch',
        description: 'Track your fitness goals with this advanced smartwatch',
        price: 299.99,
        images: ['/images/watch-1.jpg'],
        category: 'Electronics',
        subcategory: 'Wearables',
        brand: 'FitTech',
        stock: 25,
        rating: 4.2,
        reviewCount: 89,
        tags: ['fitness', 'smartwatch', 'health'],
        specifications: {
          'Display': '1.4" AMOLED',
          'Battery Life': '7 days',
          'Water Resistance': '5ATM',
        },
        sku: 'SFW-002',
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        featured: true,
        shippingInfo: {
          freeShipping: true,
          estimatedDelivery: '1-2 business days',
        }
      },
    ];

    const filteredProducts = this.filterMockProducts(mockProducts, params);
    
    return {
      products: filteredProducts,
      total: filteredProducts.length,
      page: params?.page || 1,
      limit: params?.limit || 20,
      totalPages: Math.ceil(filteredProducts.length / (params?.limit || 20)),
      hasNextPage: false,
      hasPrevPage: false,
    };
  }

  private getMockProductById(id: string): Product {
    const mockProducts = this.getMockProducts().products;
    const product = mockProducts.find(p => p.id === id);
    if (!product) {
      throw new Error('Product not found');
    }
    return product;
  }

  private getMockFeaturedProducts(): Product[] {
    return this.getMockProducts().products.filter(p => p.featured);
  }

  private getMockBestSellers(): Product[] {
    return this.getMockProducts().products.filter(p => (p as any).bestSeller);
  }

  private getMockRelatedProducts(productId: string): Product[] {
    const allProducts = this.getMockProducts().products;
    return allProducts.filter(p => p.id !== productId).slice(0, 4);
  }

  private getMockCategories(): Category[] {
    return [
      {
        id: '1',
        name: 'Electronics',
        slug: 'electronics',
        description: 'Electronic devices and gadgets',
        level: 1,
        productCount: 150,
        isActive: true,
        sortOrder: 1,
      },
      {
        id: '2',
        name: 'Audio',
        slug: 'audio',
        parentId: '1',
        level: 2,
        productCount: 45,
        isActive: true,
        sortOrder: 1,
      },
      {
        id: '3',
        name: 'Wearables',
        slug: 'wearables',
        parentId: '1',
        level: 2,
        productCount: 25,
        isActive: true,
        sortOrder: 2,
      },
    ];
  }

  private filterMockProducts(products: Product[], params?: ProductSearchParams): Product[] {
    let filtered = [...products];

    if (params?.query) {
      const query = params.query.toLowerCase();
      filtered = filtered.filter(p => 
        p.name.toLowerCase().includes(query) ||
        p.description.toLowerCase().includes(query) ||
        p.tags?.some(tag => tag.toLowerCase().includes(query))
      );
    }

    if (params?.filter) {
      const { filter } = params;
      
      if (filter.category) {
        filtered = filtered.filter(p => p.category === filter.category);
      }
      
      if (filter.brand) {
        filtered = filtered.filter(p => p.brand === filter.brand);
      }
      
      if (filter.minPrice !== undefined) {
        filtered = filtered.filter(p => (p.salePrice || p.price) >= filter.minPrice!);
      }
      
      if (filter.maxPrice !== undefined) {
        filtered = filtered.filter(p => (p.salePrice || p.price) <= filter.maxPrice!);
      }
      
      if (filter.rating !== undefined) {
        filtered = filtered.filter(p => p.rating >= filter.rating!);
      }
      
      if (filter.inStock) {
        filtered = filtered.filter(p => p.stock > 0);
      }
    }

    return filtered;
  }
}

export const productService = new ProductService();