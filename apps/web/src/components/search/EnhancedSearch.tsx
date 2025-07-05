import React, { useState, useEffect, useRef, useMemo, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDebounce } from '../../hooks/useDebounce';
import { useAppSelector } from '../../store';
import { formatPrice } from '../../utils';

interface SearchSuggestion {
  id: string;
  type: 'product' | 'category' | 'brand' | 'query';
  title: string;
  subtitle?: string;
  image?: string;
  price?: number;
  category?: string;
  brand?: string;
}

interface EnhancedSearchProps {
  placeholder?: string;
  className?: string;
  onSearch?: (query: string) => void;
  onClose?: () => void;
  autoFocus?: boolean;
}

const EnhancedSearch: React.FC<EnhancedSearchProps> = ({
  placeholder = "Search for products, brands, or categories...",
  className = "",
  onSearch,
  onClose,
  autoFocus = false
}) => {
  const navigate = useNavigate();
  const { products } = useAppSelector((state) => state.products);
  
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState<SearchSuggestion[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  const [isLoading, setIsLoading] = useState(false);
  const [hasInteracted, setHasInteracted] = useState(false);
  
  const debouncedQuery = useDebounce(query, 300);
  const inputRef = useRef<HTMLInputElement>(null);
  const suggestionsRef = useRef<HTMLDivElement>(null);

  // Popular search terms with trending indicators
  const popularSearches = [
    { term: 'iPhone 15', trending: true, searches: '10K+' },
    { term: 'MacBook Pro M3', trending: true, searches: '8.5K+' },
    { term: 'Gaming Laptop', trending: false, searches: '7.2K+' },
    { term: 'AirPods Pro', trending: true, searches: '6.8K+' },
    { term: 'Smart Watch', trending: false, searches: '5.9K+' },
    { term: 'Wireless Headphones', trending: false, searches: '5.1K+' },
    { term: 'Graphics Card RTX', trending: true, searches: '4.8K+' },
    { term: 'Mechanical Keyboard', trending: false, searches: '3.9K+' }
  ];

  // Recent searches (would come from localStorage in real app)
  const recentSearches = [
    'MacBook Air M2',
    'Sony WH-1000XM5',
    'iPad Pro',
    'Gaming Mouse'
  ];

  // Memoize categories and brands to prevent recalculation on every render
  const categoriesAndBrands = useMemo(() => {
    const categories = [...new Set(products.map(p => p.category))];
    const brands = [...new Set(products.map(p => p.brand))];
    return { categories, brands };
  }, [products]);

  // Generate search suggestions - memoized to prevent unnecessary recalculations
  const generateSuggestions = useCallback((searchQuery: string): SearchSuggestion[] => {
    if (!searchQuery.trim()) {
      const suggestions: SearchSuggestion[] = [];
      
      // Add recent searches first
      if (recentSearches.length > 0) {
        suggestions.push(...recentSearches.slice(0, 4).map((term, index) => ({
          id: `recent-${index}`,
          type: 'query' as const,
          title: term,
          subtitle: 'Recent search'
        })));
      }
      
      // Add popular/trending searches
      suggestions.push(...popularSearches.slice(0, 6).map((item, index) => ({
        id: `popular-${index}`,
        type: 'query' as const,
        title: item.term,
        subtitle: item.trending ? `🔥 Trending • ${item.searches}` : `Popular • ${item.searches}`
      })));
      
      return suggestions.slice(0, 8);
    }

    const suggestions: SearchSuggestion[] = [];
    const lowerQuery = searchQuery.toLowerCase();

    // Product suggestions
    const matchingProducts = products
      .filter(product => 
        product.name.toLowerCase().includes(lowerQuery) ||
        product.brand.toLowerCase().includes(lowerQuery) ||
        product.category.toLowerCase().includes(lowerQuery) ||
        product.description.toLowerCase().includes(lowerQuery)
      )
      .slice(0, 5)
      .map(product => ({
        id: `product-${product.slug}`,
        type: 'product' as const,
        title: product.name,
        subtitle: `${product.brand} • ${product.category}`,
        image: product.images[0],
        price: product.price,
        category: product.category,
        brand: product.brand
      }));

    suggestions.push(...matchingProducts);

    // Category suggestions
    const categories = categoriesAndBrands.categories
      .filter(category => category.toLowerCase().includes(lowerQuery))
      .slice(0, 3)
      .map((category, index) => ({
        id: `category-${index}`,
        type: 'category' as const,
        title: category,
        subtitle: 'Browse category'
      }));

    suggestions.push(...categories);

    // Brand suggestions
    const brands = categoriesAndBrands.brands
      .filter(brand => brand.toLowerCase().includes(lowerQuery))
      .slice(0, 3)
      .map((brand, index) => ({
        id: `brand-${index}`,
        type: 'brand' as const,
        title: brand,
        subtitle: 'Browse brand'
      }));

    suggestions.push(...brands);

    // Query suggestion (direct search)
    if (searchQuery.trim() && suggestions.length > 0) {
      suggestions.unshift({
        id: 'query-direct',
        type: 'query',
        title: `Search for "${searchQuery}"`,
        subtitle: `${suggestions.filter(s => s.type === 'product').length} products found`
      });
    }

    return suggestions;
  }, [products, categoriesAndBrands, recentSearches, popularSearches]);

  // Fetch suggestions when debounced query changes (only if user has interacted)
  useEffect(() => {
    if (!hasInteracted) return;
    
    setIsLoading(true);
    
    // Simulate API delay for realism
    const timer = setTimeout(() => {
      const newSuggestions = generateSuggestions(debouncedQuery);
      setSuggestions(newSuggestions);
      // Only show suggestions if the input is focused and we have suggestions
      if (document.activeElement === inputRef.current && newSuggestions.length > 0) {
        setShowSuggestions(true);
      }
      setSelectedIndex(-1);
      setIsLoading(false);
    }, 100);

    return () => clearTimeout(timer);
  }, [debouncedQuery, generateSuggestions, hasInteracted]);

  // Auto focus input
  useEffect(() => {
    if (autoFocus && inputRef.current) {
      inputRef.current.focus();
    }
  }, [autoFocus]);

  // Handle input change
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setQuery(value);
    setHasInteracted(true);
    
    if (!value.trim()) {
      setShowSuggestions(false);
      setSuggestions([]);
    }
  };

  // Handle form submission
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      executeSearch(query.trim());
    }
  };

  // Execute search
  const executeSearch = (searchQuery: string) => {
    navigate(`/products?q=${encodeURIComponent(searchQuery)}`);
    setQuery('');
    setShowSuggestions(false);
    onSearch?.(searchQuery);
    onClose?.();
  };

  // Handle suggestion selection
  const handleSuggestionClick = (suggestion: SearchSuggestion) => {
    switch (suggestion.type) {
      case 'product':
        navigate(`/products/${suggestion.id.replace('product-', '')}`);
        break;
      case 'category':
        navigate(`/products?category=${encodeURIComponent(suggestion.title)}`);
        break;
      case 'brand':
        navigate(`/products?brand=${encodeURIComponent(suggestion.title)}`);
        break;
      case 'query':
        executeSearch(suggestion.title.replace('Search for "', '').replace('"', ''));
        break;
    }
    setShowSuggestions(false);
    onClose?.();
  };

  // Handle keyboard navigation
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (!showSuggestions || suggestions.length === 0) return;

    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev < suggestions.length - 1 ? prev + 1 : 0
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev > 0 ? prev - 1 : suggestions.length - 1
        );
        break;
      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0 && suggestions[selectedIndex]) {
          handleSuggestionClick(suggestions[selectedIndex]);
        } else if (query.trim()) {
          executeSearch(query.trim());
        }
        break;
      case 'Escape':
        setShowSuggestions(false);
        setSelectedIndex(-1);
        onClose?.();
        break;
    }
  };

  // Handle click outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        inputRef.current &&
        !inputRef.current.contains(event.target as Node) &&
        suggestionsRef.current &&
        !suggestionsRef.current.contains(event.target as Node)
      ) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Get suggestion icon
  const getSuggestionIcon = (type: string) => {
    switch (type) {
      case 'product':
        return (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
          </svg>
        );
      case 'category':
        return (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
          </svg>
        );
      case 'brand':
        return (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
          </svg>
        );
      default:
        return (
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        );
    }
  };

  return (
    <div className={`relative ${className}`}>
      {/* Search Form */}
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative bg-[var(--bg-secondary)]/80 backdrop-blur-xl border border-white/10 rounded-2xl group-focus-within:border-white/30 transition-all duration-300">
          <div className="flex items-center">
            {/* Search Icon */}
            <div className="pl-5 pr-2">
              <svg className="w-5 h-5 text-[var(--text-secondary)] group-focus-within:text-[var(--accent-electric)] transition-colors duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            
            {/* Search Input */}
            <input
              ref={inputRef}
              type="text"
              value={query}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              onFocus={() => {
                setHasInteracted(true);
                // Only show suggestions when the user focuses AND we have query or suggestions
                if (query.trim()) {
                  setShowSuggestions(true);
                } else {
                  // For empty query, show popular searches
                  const newSuggestions = generateSuggestions('');
                  setSuggestions(newSuggestions);
                  setShowSuggestions(true);
                }
              }}
              placeholder={placeholder}
              className="flex-1 py-4 px-2 bg-transparent text-[var(--text-primary)] placeholder-[var(--text-secondary)]/60 text-sm focus:outline-none"
              aria-label="Search products"
              aria-expanded={showSuggestions}
              aria-haspopup="listbox"
              aria-autocomplete="list"
              role="combobox"
            />
            
            {/* Loading Indicator */}
            {isLoading && (
              <div className="px-2">
                <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/30 border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
              </div>
            )}
            
            {/* Search Button */}
            <button
              type="submit"
              className="m-1.5 px-6 py-2.5 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white text-sm font-semibold rounded-xl hover:from-[var(--accent-purple)] hover:to-[var(--accent-pink)] transform hover:scale-105 transition-all duration-300 shadow-lg hover:shadow-[var(--accent-electric)]/25"
              aria-label="Search"
            >
              <div className="flex items-center space-x-2">
                <span>Search</span>
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              </div>
            </button>
          </div>
        </div>
      </form>

      {/* Search Suggestions */}
      {showSuggestions && suggestions.length > 0 && (
        <div
          ref={suggestionsRef}
          className="absolute top-full left-0 right-0 mt-2 bg-[var(--bg-secondary)] border border-white/30 rounded-2xl shadow-2xl backdrop-blur-xl z-50 max-h-96 overflow-y-auto"
          role="listbox"
          aria-label="Search suggestions"
        >
          <div className="p-2">
            {!query.trim() && (
              <div className="px-4 py-2 text-xs text-[var(--text-secondary)] font-medium uppercase tracking-wider border-b border-white/10 mb-2">
                Popular Searches
              </div>
            )}
            
            {suggestions.map((suggestion, index) => (
              <div
                key={suggestion.id}
                onClick={() => handleSuggestionClick(suggestion)}
                className={`flex items-center space-x-3 px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 ${
                  index === selectedIndex
                    ? 'bg-[var(--accent-electric)]/20 border border-[var(--accent-electric)]/30'
                    : 'hover:bg-white/5'
                }`}
                role="option"
                aria-selected={index === selectedIndex}
              >
                {/* Suggestion Icon/Image */}
                <div className="flex-shrink-0">
                  {suggestion.image ? (
                    <img
                      src={suggestion.image}
                      alt={suggestion.title}
                      className="w-10 h-10 object-cover rounded-lg"
                    />
                  ) : (
                    <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                      suggestion.type === 'product' ? 'bg-blue-500/20 text-blue-400' :
                      suggestion.type === 'category' ? 'bg-green-500/20 text-green-400' :
                      suggestion.type === 'brand' ? 'bg-purple-500/20 text-purple-400' :
                      'bg-gray-500/20 text-gray-400'
                    }`}>
                      {getSuggestionIcon(suggestion.type)}
                    </div>
                  )}
                </div>

                {/* Suggestion Content */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <h4 className="text-sm font-medium text-[var(--text-primary)] truncate">
                      {suggestion.title}
                    </h4>
                    {suggestion.price && (
                      <span className="text-sm font-semibold text-[var(--accent-electric)] ml-2">
                        {formatPrice(suggestion.price)}
                      </span>
                    )}
                  </div>
                  {suggestion.subtitle && (
                    <p className="text-xs text-[var(--text-secondary)] truncate mt-1">
                      {suggestion.subtitle}
                    </p>
                  )}
                </div>

                {/* Navigation Arrow */}
                <div className="flex-shrink-0">
                  <svg className="w-4 h-4 text-[var(--text-secondary)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default EnhancedSearch;