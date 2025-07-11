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
      // Use single categories endpoint - let Laravel return what it has in database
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
      console.error('❌ Failed to fetch categories:', apiError);
      
      // Clear cache on error
      this.clearCache();
      
      // Return empty array instead of mock data
      return [];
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
      const response = await api.post('/categories', categoryData);
      console.log('📡 Create category response:', response.data);
      
      // Clear cache after creating
      this.clearCache();
      
      console.log('✅ Category created successfully');
      return response.data.category || response.data;
    } catch (error: unknown) {
      console.error('❌ Failed to create category:', error);
      this.clearCache();
      throw error;
    }
  }

  // Update category
  async updateCategory(categoryId: string | number, categoryData: { name?: string; description?: string; is_active?: boolean }): Promise<Category> {
    try {
      console.log('Updating category:', categoryId, categoryData);
      const response = await api.put(`/categories/${categoryId}`, categoryData);
      
      // Clear cache after updating
      this.clearCache();
      
      console.log('✅ Category updated successfully');
      return response.data.category || response.data;
    } catch (error: unknown) {
      console.error('❌ Failed to update category:', error);
      this.clearCache();
      throw error;
    }
  }

  // Delete category
  async deleteCategory(categoryId: string | number): Promise<void> {
    try {
      console.log('Deleting category:', categoryId);
      await api.delete(`/categories/${categoryId}`);
      
      // Clear cache after deleting
      this.clearCache();
      
      console.log('✅ Category deleted successfully');
    } catch (error: unknown) {
      console.error('❌ Failed to delete category:', error);
      this.clearCache();
      throw error;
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