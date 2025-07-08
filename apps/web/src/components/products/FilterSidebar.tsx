import React from 'react';
import { Card, Input, Button } from '../shared';
import { useAppSelector } from '../../store';
import { selectActiveCategories } from '../../store/slices/categoriesSlice';
import type { ProductFilter } from '../../types';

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
  const categories = useAppSelector(selectActiveCategories);

  const priceRanges = [
    { label: 'Under $25', min: 0, max: 25 },
    { label: '$25 - $50', min: 25, max: 50 },
    { label: '$50 - $100', min: 50, max: 100 },
    { label: '$100 - $200', min: 100, max: 200 },
    { label: '$200 - $500', min: 200, max: 500 },
    { label: '$500 - $1000', min: 500, max: 1000 },
    { label: 'Over $1000', min: 1000, max: undefined },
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
        {/* Categories Filter */}
        <div className="border-t border-white/10 pt-6">
          <h4 className="text-base font-semibold text-[var(--text-primary)] mb-4 flex items-center space-x-2">
            <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-lg flex items-center justify-center">
              <svg className="w-3 h-3 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <span>Categories</span>
          </h4>
          
          <div className="space-y-2">
            {/* All Categories Option */}
            <label className="group flex items-center cursor-pointer py-2 px-3 rounded-lg hover:bg-white/5 transition-all duration-300">
              <input
                type="radio"
                name="category"
                checked={!filters.category}
                onChange={() => onFilterChange({ category: undefined })}
                className="sr-only"
              />
              <div className={`w-4 h-4 rounded-full border-2 mr-3 flex items-center justify-center transition-all duration-300 ${
                !filters.category
                  ? 'border-[var(--accent-electric)] bg-[var(--accent-electric)]'
                  : 'border-white/30 group-hover:border-[var(--accent-electric)]/50'
              }`}>
                {!filters.category && (
                  <div className="w-2 h-2 bg-white rounded-full"></div>
                )}
              </div>
              <span className={`text-sm transition-colors duration-300 ${
                !filters.category
                  ? 'text-[var(--text-primary)] font-medium'
                  : 'text-[var(--text-secondary)] group-hover:text-[var(--text-primary)]'
              }`}>
                All Categories
              </span>
              <span className="ml-auto text-xs text-[var(--text-secondary)]">
                {categories.reduce((sum, cat) => sum + (cat.productCount || 0), 0)}
              </span>
            </label>

            {/* Individual Categories */}
            {categories.map((category) => (
              <label key={category.id} className="group flex items-center cursor-pointer py-2 px-3 rounded-lg hover:bg-white/5 transition-all duration-300">
                <input
                  type="radio"
                  name="category"
                  checked={filters.category === category.name}
                  onChange={() => onFilterChange({ category: category.name })}
                  className="sr-only"
                />
                <div className={`w-4 h-4 rounded-full border-2 mr-3 flex items-center justify-center transition-all duration-300 ${
                  filters.category === category.name
                    ? 'border-[var(--accent-electric)] bg-[var(--accent-electric)]'
                    : 'border-white/30 group-hover:border-[var(--accent-electric)]/50'
                }`}>
                  {filters.category === category.name && (
                    <div className="w-2 h-2 bg-white rounded-full"></div>
                  )}
                </div>
                <span className={`text-sm transition-colors duration-300 ${
                  filters.category === category.name
                    ? 'text-[var(--text-primary)] font-medium'
                    : 'text-[var(--text-secondary)] group-hover:text-[var(--text-primary)]'
                }`}>
                  {category.name}
                </span>
                <span className="ml-auto text-xs text-[var(--text-secondary)]">
                  {category.productCount || 0}
                </span>
              </label>
            ))}
          </div>
        </div>

        {/* Price Range Filter */}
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
            {/* Custom Price Range Inputs */}
            <div className="flex space-x-2">
              <Input
                type="number"
                placeholder="Min"
                value={filters.minPrice || ''}
                onChange={(e) => onFilterChange({ minPrice: e.target.value ? Number(e.target.value) : undefined })}
                leftIcon={<span className="text-sm font-medium">$</span>}
                fullWidth
              />
              <Input
                type="number"
                placeholder="Max"
                value={filters.maxPrice || ''}
                onChange={(e) => onFilterChange({ maxPrice: e.target.value ? Number(e.target.value) : undefined })}
                leftIcon={<span className="text-sm font-medium">$</span>}
                fullWidth
              />
            </div>
            
            {/* Quick Price Range Presets */}
            <div className="space-y-2">
              {priceRanges.map((range) => (
                <label key={range.label} className="group flex items-center cursor-pointer py-2 px-3 rounded-lg hover:bg-white/5 transition-all duration-300">
                  <input
                    type="radio"
                    name="priceRange"
                    checked={filters.minPrice === range.min && filters.maxPrice === range.max}
                    onChange={() => onFilterChange({ minPrice: range.min, maxPrice: range.max })}
                    className="sr-only"
                  />
                  <div className={`w-4 h-4 border-2 rounded-full transition-all duration-300 mr-3 ${
                    filters.minPrice === range.min && filters.maxPrice === range.max
                      ? 'border-[var(--accent-electric)] bg-[var(--accent-electric)]'
                      : 'border-white/30 group-hover:border-[var(--accent-electric)] group-hover:scale-110'
                  }`}>
                    {filters.minPrice === range.min && filters.maxPrice === range.max && (
                      <div className="w-2 h-2 m-1 bg-white rounded-full"></div>
                    )}
                  </div>
                  <span className="text-sm text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300 font-medium">{range.label}</span>
                </label>
              ))}
            </div>

            {/* Clear Price Filter */}
            {(filters.minPrice || filters.maxPrice) && (
              <button
                onClick={() => onFilterChange({ minPrice: undefined, maxPrice: undefined })}
                className="w-full mt-3 py-2 px-3 text-sm font-medium text-[var(--text-secondary)] hover:text-[var(--accent-electric)] border border-white/20 rounded-lg hover:border-[var(--accent-electric)]/30 transition-all duration-300"
              >
                Clear Price Filter
              </button>
            )}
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
            value={filters.sortBy || 'created_at'}
            onChange={(e) => onFilterChange({ sortBy: e.target.value as any })}
            className="w-full glass border border-white/20 rounded-lg px-3 py-2 text-sm text-[var(--text-primary)] bg-transparent focus:border-[var(--accent-electric)] focus:outline-none transition-colors duration-300"
          >
            <option value="created_at" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Newest First</option>
            <option value="name" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Name A-Z</option>
            <option value="price" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Price: Low to High</option>
            <option value="average_rating" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Highest Rated</option>
          </select>
        </div>
      </div>
    </Card>
  );
};

export default FilterSidebar;