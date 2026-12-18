import React from 'react';
import { Card, Input, Button } from '../shared';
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
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-bold text-[var(--text-primary)] flex items-center space-x-2">
          <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center">
            <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
            </svg>
          </div>
          <span>Filters</span>
        </h3>
        <Button
          variant="ghost"
          size="sm"
          onClick={(e) => {
            e.preventDefault();
            e.stopPropagation();
            onClearFilters();
          }}
          leftIcon={
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          }
        >
          Clear
        </Button>
      </div>

      <div className="space-y-6">

        {/* Price Range Filter */}
        <div className="border-t border-white/10 pt-4">
          <h4 className="text-sm font-semibold text-[var(--text-primary)] mb-3 flex items-center space-x-2">
            <div className="w-5 h-5 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-md flex items-center justify-center">
              <svg className="w-3 h-3 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
              </svg>
            </div>
            <span>Price Range</span>
          </h4>
          
          <div className="space-y-3">
            {/* Custom Price Range Inputs */}
            <div className="flex space-x-2">
              <div className="flex-1">
                <Input
                  type="number"
                  placeholder="Min"
                  value={filters.minPrice || ''}
                  onChange={(e) => onFilterChange({ minPrice: e.target.value ? Number(e.target.value) : undefined })}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      e.stopPropagation();
                    }
                  }}
                  className="text-sm"
                  fullWidth
                />
              </div>
              <div className="flex-1">
                <Input
                  type="number"
                  placeholder="Max"
                  value={filters.maxPrice || ''}
                  onChange={(e) => onFilterChange({ maxPrice: e.target.value ? Number(e.target.value) : undefined })}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      e.stopPropagation();
                    }
                  }}
                  className="text-sm"
                  fullWidth
                />
              </div>
            </div>
            
            {/* Quick Price Range Presets */}
            <div className="space-y-1">
              {priceRanges.map((range) => (
                <label key={range.label} className="group flex items-center cursor-pointer py-1.5 px-2 rounded-md hover:bg-white/5 transition-all duration-300">
                  <input
                    type="radio"
                    name="priceRange"
                    checked={filters.minPrice === range.min && filters.maxPrice === range.max}
                    onChange={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      onFilterChange({ minPrice: range.min, maxPrice: range.max });
                    }}
                    className="sr-only"
                  />
                  <div className={`w-3 h-3 border-2 rounded-full transition-all duration-300 mr-2 ${
                    filters.minPrice === range.min && filters.maxPrice === range.max
                      ? 'border-[var(--accent-electric)] bg-[var(--accent-electric)]'
                      : 'border-white/30 group-hover:border-[var(--accent-electric)] group-hover:scale-110'
                  }`}>
                    {filters.minPrice === range.min && filters.maxPrice === range.max && (
                      <div className="w-1 h-1 m-0.5 bg-white rounded-full"></div>
                    )}
                  </div>
                  <span className="text-xs text-[var(--text-secondary)] group-hover:text-[var(--text-primary)] transition-colors duration-300 font-medium">{range.label}</span>
                </label>
              ))}
            </div>

            {/* Clear Price Filter */}
            {(filters.minPrice || filters.maxPrice) && (
              <button
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  onFilterChange({ minPrice: undefined, maxPrice: undefined });
                }}
                className="w-full mt-2 py-1.5 px-2 text-xs font-medium text-[var(--text-secondary)] hover:text-[var(--accent-electric)] border border-white/20 rounded-md hover:border-[var(--accent-electric)]/30 transition-all duration-300"
              >
                Clear Price Filter
              </button>
            )}
          </div>
        </div>

      </div>
    </Card>
  );
};

export default FilterSidebar;