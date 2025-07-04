import React, { useEffect, useState } from 'react';
import { Card, Input, Button } from '../shared';
import { productService } from '../../services/productService';
import type { ProductFilter, Category } from '../../types';

interface FilterSidebarProps {
  filters: ProductFilter;
  onFilterChange: (newFilters: Partial<ProductFilter>) => void;
  onClearFilters: () => void;
}

const FilterSidebar: React.FC<FilterSidebarProps> = ({
  filters,
  onFilterChange,
  onClearFilters
}) => {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loadingCategories, setLoadingCategories] = useState(true);

  // Fetch categories from backend
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setLoadingCategories(true);
        const fetchedCategories = await productService.getCategories();
        setCategories(fetchedCategories);
      } catch (error) {
        console.error('Failed to fetch categories:', error);
        // Fallback to hardcoded categories if API fails
        setCategories([
          { id: '1', name: 'Laptops', slug: 'laptops', description: '', level: 0, productCount: 0, isActive: true, sortOrder: 1 },
          { id: '2', name: 'Smartphones', slug: 'smartphones', description: '', level: 0, productCount: 0, isActive: true, sortOrder: 2 },
          { id: '3', name: 'Gaming', slug: 'gaming', description: '', level: 0, productCount: 0, isActive: true, sortOrder: 3 },
          { id: '4', name: 'Audio', slug: 'audio', description: '', level: 0, productCount: 0, isActive: true, sortOrder: 4 },
          { id: '5', name: 'Accessories', slug: 'accessories', description: '', level: 0, productCount: 0, isActive: true, sortOrder: 5 },
        ]);
      } finally {
        setLoadingCategories(false);
      }
    };

    fetchCategories();
  }, []);

  const priceRanges = [
    { label: 'Under $25', min: 0, max: 25 },
    { label: '$25 - $50', min: 25, max: 50 },
    { label: '$50 - $100', min: 50, max: 100 },
    { label: '$100 - $200', min: 100, max: 200 },
    { label: 'Over $200', min: 200, max: undefined },
  ];

  const brands = ['Apple', 'Samsung', 'Google', 'Microsoft', 'Sony', 'Dell', 'HP', 'Lenovo', 'ASUS', 'Logitech'];


  const sortOptions = [
    { value: 'featured', label: 'Featured' },
    { value: 'price-low', label: 'Price: Low to High' },
    { value: 'price-high', label: 'Price: High to Low' },
    { value: 'rating', label: 'Customer Rating' },
    { value: 'newest', label: 'Newest First' },
    { value: 'bestseller', label: 'Best Sellers' }
  ];

  return (
    <Card variant="glass" className="animate-fade-in-left">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-xl font-bold text-[var(--text-primary)] flex items-center space-x-3">
          <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
            </svg>
          </div>
          <span>Filters</span>
        </h3>
        <Button
          variant="ghost"
          size="sm"
          onClick={onClearFilters}
          icon={
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          }
        >
          Clear
        </Button>
      </div>

      <div className="space-y-8">
        {/* Price Range */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <span>Price Range</span>
          </h4>
          
          <div className="space-y-4">
            <div className="flex space-x-2">
              <Input
                type="number"
                placeholder="Min"
                value={(filters as any).minPrice || ''}
                onChange={(e) => onFilterChange({ minPrice: e.target.value ? Number(e.target.value) : undefined } as any)}
                leftIcon={<span className="text-sm font-medium">$</span>}
                fullWidth
              />
              <Input
                type="number"
                placeholder="Max"
                value={(filters as any).maxPrice || ''}
                onChange={(e) => onFilterChange({ maxPrice: e.target.value ? Number(e.target.value) : undefined } as any)}
                leftIcon={<span className="text-sm font-medium">$</span>}
                fullWidth
              />
            </div>
            
            <div className="space-y-2">
              {priceRanges.map((range) => (
                <label key={range.label} className="group flex items-center cursor-pointer py-1 px-2 rounded-lg hover:bg-white/5 transition-all duration-300">
                  <input
                    type="radio"
                    name="priceRange"
                    onChange={() => onFilterChange({ minPrice: range.min, maxPrice: range.max })}
                    className="sr-only"
                  />
                  <div className="w-4 h-4 border-2 border-white/30 rounded-full group-hover:border-[var(--accent-electric)] transition-all duration-300 group-hover:scale-110 mr-3"></div>
                  <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300 font-medium">{range.label}</span>
                </label>
              ))}
            </div>
          </div>
        </div>

        {/* Brands */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-[var(--accent-purple)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 7.172V5L8 4z" />
              </svg>
            </div>
            <span>Premium Brands</span>
          </h4>
          
          <div className="space-y-2">
            {brands.map((brand) => (
              <label key={brand} className="group flex items-center cursor-pointer py-1 px-2 rounded-lg hover:bg-white/5 transition-all duration-300">
                <input
                  type="checkbox"
                  checked={(filters as any).brand === brand}
                  onChange={(e) => onFilterChange({ brand: e.target.checked ? brand : undefined } as any)}
                  className="sr-only"
                />
                <div className="w-4 h-4 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 group-hover:scale-110 mr-3"></div>
                <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300 font-medium">{brand}</span>
              </label>
            ))}
          </div>
        </div>

        {/* Rating */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-yellow-500/20 to-orange-500/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
              </svg>
            </div>
            <span>Customer Rating</span>
          </h4>
          
          <div className="space-y-3">
            {[4, 3, 2, 1].map((rating) => (
              <label key={rating} className="group flex items-center cursor-pointer">
                <input
                  type="radio"
                  name="rating"
                  onChange={() => onFilterChange({ rating })}
                  className="sr-only"
                />
                <div className="w-5 h-5 border-2 border-white/30 rounded-full group-hover:border-[var(--accent-electric)] transition-all duration-300 mr-3"></div>
                <div className="flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <svg
                      key={i}
                      className={`w-4 h-4 ${i < rating ? 'text-yellow-400' : 'text-white/20'}`}
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                    </svg>
                  ))}
                  <span className="ml-2 text-sm text-[var(--text-secondary)]">& Up</span>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Categories */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-blue-500/20 to-indigo-500/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <span>Categories</span>
          </h4>
          
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {loadingCategories ? (
              <div className="text-sm text-[var(--text-secondary)] py-2">Loading categories...</div>
            ) : (
              categories.map((category) => (
                <label key={category.id} className="group flex items-center cursor-pointer py-1 px-2 rounded-lg hover:bg-white/5 transition-all duration-300">
                  <input
                    type="checkbox"
                    checked={(filters as any).category === category.name}
                    onChange={(e) => onFilterChange({ category: e.target.checked ? category.name : undefined } as any)}
                    className="sr-only"
                  />
                  <div className="w-4 h-4 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 group-hover:scale-110 mr-3"></div>
                  <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300 font-medium">
                    {category.name}
                    {category.productCount > 0 && (
                      <span className="ml-2 text-xs text-[var(--text-tertiary)]">({category.productCount})</span>
                    )}
                  </span>
                </label>
              ))
            )}
          </div>
        </div>

        {/* Availability & Features */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-green-500/20 to-emerald-500/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <span>Features</span>
          </h4>
          
          <div className="space-y-3">
            <label className="group flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={(filters as any).inStock || false}
                onChange={(e) => onFilterChange({ inStock: e.target.checked || undefined } as any)}
                className="sr-only"
              />
              <div className="w-5 h-5 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 mr-3"></div>
              <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300">In Stock Only</span>
            </label>

            <label className="group flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={(filters as any).freeShipping || false}
                onChange={(e) => onFilterChange({ freeShipping: e.target.checked || undefined } as any)}
                className="sr-only"
              />
              <div className="w-5 h-5 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 mr-3"></div>
              <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300">Free Shipping</span>
            </label>

            <label className="group flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={(filters as any).onSale || false}
                onChange={(e) => onFilterChange({ onSale: e.target.checked || undefined } as any)}
                className="sr-only"
              />
              <div className="w-5 h-5 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 mr-3"></div>
              <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300">On Sale</span>
            </label>

            <label className="group flex items-center cursor-pointer">
              <input
                type="checkbox"
                checked={(filters as any).newArrival || false}
                onChange={(e) => onFilterChange({ newArrival: e.target.checked || undefined } as any)}
                className="sr-only"
              />
              <div className="w-5 h-5 border-2 border-white/30 rounded group-hover:border-[var(--accent-electric)] transition-all duration-300 mr-3"></div>
              <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300">New Arrivals</span>
            </label>
          </div>
        </div>

        {/* Sort By */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-orange-500/20 to-red-500/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4" />
              </svg>
            </div>
            <span>Sort By</span>
          </h4>
          
          <select 
            value={(filters as any).sortBy || 'featured'}
            onChange={(e) => onFilterChange({ sortBy: e.target.value } as any)}
            className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm text-[var(--text-primary)] bg-transparent focus:border-[var(--accent-electric)] focus:outline-none transition-colors duration-300"
          >
            {sortOptions.map((option) => (
              <option key={option.value} value={option.value} className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">
                {option.label}
              </option>
            ))}
          </select>
        </div>
      </div>
    </Card>
  );
};

export default FilterSidebar;