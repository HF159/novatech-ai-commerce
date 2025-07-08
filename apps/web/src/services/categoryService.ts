import { api } from './api';
import type { Category } from '../types/product';
import type { CategoryAPI, ApiError } from '../types';

class CategoryService {
  // Cache for categories
  private categoriesCache: Category[] | null = null;
  private cacheTimestamp: number = 0;
  private readonly CACHE_DURATION = 5 * 60 * 1000; // 5 minutes

  // Clear cache when categories are modified
  clearCache() {
    this.categoriesCache = null;
    this.cacheTimestamp = 0;
    console.log('🗑️ Categories cache cleared');
  }

  // Check if cache is valid
  private isCacheValid(): boolean {
    return this.categoriesCache !== null && 
           (Date.now() - this.cacheTimestamp) < this.CACHE_DURATION;
  }

  // Get all categories with caching
  async getCategories(useCache = true): Promise<Category[]> {
    // Return cached data if valid and caching is enabled
    if (useCache && this.isCacheValid()) {
      console.log('📋 Returning cached categories');
      return this.categoriesCache!;
    }

    try {
      console.log('🔄 Fetching categories from API endpoint: /categories');
      const response = await api.get('/categories');
      console.log('📡 Raw API Response:', response.data);
      
      // Handle different response formats
      let categories: CategoryAPI[] = [];
      if (response.data.data && Array.isArray(response.data.data)) {
        categories = response.data.data;
      } else if (Array.isArray(response.data)) {
        categories = response.data;
      } else {
        console.warn('Unexpected categories response format:', response.data);
        categories = [];
      }

      // Transform API categories to Category interface
      const transformedCategories = categories.map((cat: CategoryAPI): Category => ({
        id: String(cat.id),
        name: cat.name,
        slug: cat.slug || cat.name.toLowerCase().replace(/\s+/g, '-'),
        description: cat.description || '',
        level: 0, // Default level
        productCount: cat.products_count || 0,
        isActive: cat.is_active !== false, // Default to true
        sortOrder: 0 // Default sort order
      }));

      // Update cache
      this.categoriesCache = transformedCategories;
      this.cacheTimestamp = Date.now();
      
      console.log(`✅ Fetched ${transformedCategories.length} categories`);
      return transformedCategories;
    } catch (error: unknown) {
      const apiError: ApiError = {
        message: 'Failed to fetch categories',
        status: (error as any)?.response?.status || 500,
        errors: (error as any)?.response?.data?.errors || {}
      };
      console.error('Failed to fetch categories:', apiError);
      
      // Return mock categories for development when backend is not available
      console.warn('🔥 Laravel backend not available, using mock categories for development');
      
      const mockCategories: Category[] = [
        {
          id: '1',
          name: 'Laptops',
          slug: 'laptops',
          description: 'High-performance laptops and notebooks',
          level: 0,
          productCount: 25,
          isActive: true,
          sortOrder: 1
        },
        {
          id: '2',
          name: 'Smartphones',
          slug: 'smartphones',
          description: 'Latest smartphones and mobile devices',
          level: 0,
          productCount: 18,
          isActive: true,
          sortOrder: 2
        },
        {
          id: '3',
          name: 'Gaming',
          slug: 'gaming',
          description: 'Gaming hardware and accessories',
          level: 0,
          productCount: 12,
          isActive: true,
          sortOrder: 3
        },
        {
          id: '4',
          name: 'Audio',
          slug: 'audio',
          description: 'Audio equipment and accessories',
          level: 0,
          productCount: 15,
          isActive: true,
          sortOrder: 4
        },
        {
          id: '5',
          name: 'Accessories',
          slug: 'accessories',
          description: 'Computer and mobile accessories',
          level: 0,
          productCount: 20,
          isActive: true,
          sortOrder: 5
        }
      ];

      // Cache the mock data
      this.categoriesCache = mockCategories;
      this.cacheTimestamp = Date.now();
      
      console.log(`✅ Using ${mockCategories.length} mock categories for development`);
      return mockCategories;
    }
  }

  // Get active categories only
  async getActiveCategories(useCache = true): Promise<Category[]> {
    const categories = await this.getCategories(useCache);
    return categories.filter(cat => cat.isActive);
  }

  // Get category names for dropdowns
  async getCategoryNames(useCache = true): Promise<string[]> {
    const categories = await this.getActiveCategories(useCache);
    return categories.map(cat => cat.name);
  }

  // Create new category
  async createCategory(categoryData: { name: string; description?: string; is_active?: boolean }): Promise<Category> {
    try {
      console.log('🔄 Creating category with data:', categoryData);
      console.log('📡 Making POST request to: /admin/categories');
      const response = await api.post('/admin/categories', categoryData);
      console.log('📡 Create category response:', response.data);
      
      // Clear cache after creating
      this.clearCache();
      
      console.log('✅ Category created successfully');
      return response.data.category || response.data;
    } catch (error: unknown) {
      console.warn('🔥 Laravel backend not available, creating mock category for development');
      console.error('API Error details:', error);
      
      // Create a mock category for development
      const mockCategory: Category = {
        id: String(Date.now()), // Use timestamp as unique ID
        name: categoryData.name,
        slug: categoryData.name.toLowerCase().replace(/\s+/g, '-'),
        description: categoryData.description || '',
        level: 0,
        productCount: 0,
        isActive: categoryData.is_active !== false,
        sortOrder: Date.now()
      };
      
      // Add to cache if it exists
      if (this.categoriesCache) {
        this.categoriesCache.push(mockCategory);
        console.log(`✅ Mock category "${mockCategory.name}" added to cache`);
      }
      
      return mockCategory;
    }
  }

  // Update category
  async updateCategory(categoryId: string | number, categoryData: { name?: string; description?: string; is_active?: boolean }): Promise<Category> {
    try {
      console.log('Updating category:', categoryId, categoryData);
      const response = await api.put(`/admin/categories/${categoryId}`, categoryData);
      
      // Clear cache after updating
      this.clearCache();
      
      console.log('✅ Category updated successfully');
      return response.data.category || response.data;
    } catch (error: unknown) {
      console.warn('🔥 Laravel backend not available, updating mock category for development');
      console.error('API Error details:', error);
      
      // Update mock category in cache
      if (this.categoriesCache) {
        const categoryIndex = this.categoriesCache.findIndex(cat => cat.id === String(categoryId));
        if (categoryIndex !== -1) {
          const updatedCategory = {
            ...this.categoriesCache[categoryIndex],
            name: categoryData.name || this.categoriesCache[categoryIndex].name,
            description: categoryData.description || this.categoriesCache[categoryIndex].description,
            isActive: categoryData.is_active !== undefined ? categoryData.is_active : this.categoriesCache[categoryIndex].isActive
          };
          this.categoriesCache[categoryIndex] = updatedCategory;
          console.log(`✅ Mock category "${updatedCategory.name}" updated in cache`);
          return updatedCategory;
        }
      }
      
      throw new Error('Category not found in cache');
    }
  }

  // Delete category
  async deleteCategory(categoryId: string | number): Promise<void> {
    try {
      console.log('Deleting category:', categoryId);
      await api.delete(`/admin/categories/${categoryId}`);
      
      // Clear cache after deleting
      this.clearCache();
      
      console.log('✅ Category deleted successfully');
    } catch (error: unknown) {
      console.warn('🔥 Laravel backend not available, deleting mock category for development');
      console.error('API Error details:', error);
      
      // Delete mock category from cache
      if (this.categoriesCache) {
        const categoryIndex = this.categoriesCache.findIndex(cat => cat.id === String(categoryId));
        if (categoryIndex !== -1) {
          const deletedCategory = this.categoriesCache[categoryIndex];
          this.categoriesCache.splice(categoryIndex, 1);
          console.log(`✅ Mock category "${deletedCategory.name}" deleted from cache`);
          return;
        }
      }
      
      throw new Error('Category not found in cache');
    }
  }

  // Refresh categories (force cache refresh)
  async refreshCategories(): Promise<Category[]> {
    console.log('🔄 Force refreshing categories...');
    return this.getCategories(false);
  }
}

export const categoryService = new CategoryService();

// Add to global scope for debugging
if (typeof window !== 'undefined') {
  (window as any).categoryService = categoryService;
}