import React, { useEffect, useState, useMemo, useCallback, useRef } from 'react';
import { useDebounce } from '../../hooks/useDebounce';
import { Link, useSearchParams } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProducts, searchProducts, updateFilters, clearFilters } from '../../store/slices/productsSlice';
import { addToCartHybrid } from '../../store/slices/cartSlice';
import { addToWishlist, removeFromWishlist } from '../../store/slices/wishlistSlice';
import { addToast } from '../../store/slices/uiSlice';
import { formatPrice } from '../../utils';
import FilterSidebar from './FilterSidebar';
import SearchHighlight from '../search/SearchHighlight';
import type { Product, ProductFilter } from '../../types';

const ProductList: React.FC = () => {
  const dispatch = useAppDispatch();
  const [searchParams, setSearchParams] = useSearchParams();
  const { searchResults, isLoading, filters } = useAppSelector((state) => state.products);
  // Get cart and wishlist items - we'll handle optimization in the ProductCard component
  const cartItems = useAppSelector((state) => state.cart.items);
  const wishlistItems = useAppSelector((state) => state.wishlist.items);

  const [showFilters, setShowFilters] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const lastParamsRef = useRef<string>('');
  const lastClickRef = useRef<number>(0);

  const query = searchParams.get('q') || '';
  const category = searchParams.get('category') || '';

  // Debounce price filters to prevent excessive API calls
  const debouncedMinPrice = useDebounce(filters.minPrice, 500);
  const debouncedMaxPrice = useDebounce(filters.maxPrice, 500);

  // Memoize search parameters with debounced filter values
  const memoizedSearchParams = useMemo(() => {
    return {
      query: query || undefined,
      filter: {
        minPrice: debouncedMinPrice,
        maxPrice: debouncedMaxPrice,
        category: category || filters.category,
      } as ProductFilter,
      page: currentPage,
      limit: 12,
    };
  }, [query, category, debouncedMinPrice, debouncedMaxPrice, currentPage]);

  useEffect(() => {
    // Create a unique string representation of the params to prevent duplicate calls
    const paramsString = JSON.stringify(memoizedSearchParams);
    
    // Prevent duplicate API calls with the same parameters
    if (lastParamsRef.current === paramsString) {
      console.log('🔄 ProductList: Skipping duplicate API call');
      return;
    }
    
    // Prevent API calls if already loading to avoid multiple refreshes
    if (isLoading) {
      console.log('🔄 ProductList: Skipping API call - already loading');
      return;
    }
    
    console.log('🔄 ProductList: Making API call with params:', memoizedSearchParams);
    lastParamsRef.current = paramsString;
    
    if (query) {
      dispatch(searchProducts(memoizedSearchParams));
    } else {
      dispatch(fetchProducts(memoizedSearchParams));
    }
  }, [dispatch, memoizedSearchParams, query, isLoading]);

  const handleFilterChange = useCallback((newFilters: Partial<ProductFilter>) => {
    dispatch(updateFilters(newFilters));
    setCurrentPage(1);
  }, [dispatch]);

  const handleClearFilters = useCallback(() => {
    dispatch(clearFilters());
    setSearchParams({});
    setCurrentPage(1);
  }, [dispatch, setSearchParams]);

  const handleAddToCart = useCallback((product: Product, event?: React.MouseEvent) => {
    // Prevent default event bubbling that might cause page refresh
    event?.preventDefault?.();
    event?.stopPropagation?.();
    
    // Prevent rapid clicking (debounce)
    const now = Date.now();
    if (now - lastClickRef.current < 500) {
      console.log('🛒 AddToCart: Preventing rapid click');
      return;
    }
    lastClickRef.current = now;
    
    // Use hybrid action for immediate UI response with server sync
    dispatch(addToCartHybrid({ product, quantity: 1 }));
    
    dispatch(addToast({
      type: 'success',
      title: 'Added to Cart',
      message: `${product.name} has been added to your cart.`,
    }));
  }, [dispatch]);

  const handleWishlistToggle = useCallback((product: Product, currentIsInWishlist: boolean, event?: React.MouseEvent) => {
    // Prevent default event bubbling that might cause page refresh
    event?.preventDefault?.();
    event?.stopPropagation?.();
    
    // Prevent rapid clicking (debounce)
    const now = Date.now();
    if (now - lastClickRef.current < 500) {
      console.log('❤️ WishlistToggle: Preventing rapid click');
      return;
    }
    lastClickRef.current = now;
    
    if (currentIsInWishlist) {
      dispatch(removeFromWishlist(product.id));
      dispatch(addToast({
        type: 'info',
        title: 'Removed from Wishlist',
        message: `${product.name} has been removed from your wishlist.`,
      }));
    } else {
      dispatch(addToWishlist(product));
      dispatch(addToast({
        type: 'success',
        title: 'Added to Wishlist',
        message: `${product.name} has been added to your wishlist.`,
      }));
    }
  }, [dispatch]);

  // Removed isInCart and isInWishlist functions - now handled inside ProductCard component

  const products = searchResults?.products || [];
  const totalPages = searchResults?.totalPages || 1;


  // Create a separate component for each product card with its own cart/wishlist state
  const ProductCardWithState = React.memo(({ product }: { product: Product }) => {
    const [isAddingToCart, setIsAddingToCart] = useState(false);
    const [isTogglingWishlist, setIsTogglingWishlist] = useState(false);
    
    // Use individual selectors for each product to minimize re-renders
    const isProductInCart = useAppSelector((state) => 
      state.cart.items.some(item => item.product.id === product.id)
    );
    const isProductInWishlist = useAppSelector((state) => 
      state.wishlist.items.some(item => item.product.id === product.id)
    );
    
    const handleAddToCartWithLoading = useCallback(async (product: Product, event?: React.MouseEvent) => {
      if (isAddingToCart) return;
      
      setIsAddingToCart(true);
      try {
        await handleAddToCart(product, event);
      } finally {
        // Small delay to show the state change
        setTimeout(() => setIsAddingToCart(false), 300);
      }
    }, [isAddingToCart]);
    
    const handleWishlistToggleWithLoading = useCallback(async (product: Product, currentIsInWishlist: boolean, event?: React.MouseEvent) => {
      if (isTogglingWishlist) return;
      
      setIsTogglingWishlist(true);
      try {
        await handleWishlistToggle(product, currentIsInWishlist, event);
      } finally {
        // Small delay to show the state change
        setTimeout(() => setIsTogglingWishlist(false), 300);
      }
    }, [isTogglingWishlist]);
    
    return (
    <article 
      className="group product-card p-0 overflow-hidden hover:scale-[1.02] transition-all duration-300 focus-within:ring-2 focus-within:ring-[var(--accent-electric)] focus-within:ring-offset-2 focus-within:ring-offset-[var(--bg-primary)] rounded-2xl"
      role="article"
      aria-label={`${product.name} - ${formatPrice(product.price)} - ${product.rating} stars - ${product.stock > 0 ? 'In stock' : 'Out of stock'}`}
    >
      <div className="relative overflow-hidden">
        <Link 
          to={`/products/${product.slug}`}
          className="block focus:outline-none"
          aria-label={`View details for ${product.name}`}
        >
          <img
            src={product.images[0] || '/placeholder-product.jpg'}
            alt={`${product.name} product image`}
            className="w-full h-56 object-cover group-hover:scale-110 transition-transform duration-700"
            loading="lazy"
          />
        </Link>
        
        {/* Modern Gradient Overlay */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/20 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
        
        {/* Premium Badges - Removed sale badges */}
        <div className="absolute top-3 left-3 space-y-2">
          {(product as any).newArrival && (
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-[var(--accent-neon)] to-green-400 text-black shadow-lg">
              ✨ New
            </span>
          )}
        </div>

        {/* Premium Wishlist Button */}
        <button
          onClick={(e) => handleWishlistToggleWithLoading(product, isProductInWishlist, e)}
          disabled={isTogglingWishlist}
          className={`absolute top-3 right-3 p-2.5 rounded-full backdrop-blur-md transition-all duration-300 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-transparent ${
            isProductInWishlist
              ? 'bg-gradient-to-r from-pink-500 to-red-500 text-white shadow-lg'
              : 'bg-white/20 text-white hover:bg-white/30 border border-white/30'
          } ${isTogglingWishlist ? 'opacity-50 cursor-not-allowed' : ''}`}
          aria-label={isProductInWishlist ? `Remove ${product.name} from wishlist` : `Add ${product.name} to wishlist`}
          title={isProductInWishlist ? 'Remove from wishlist' : 'Add to wishlist'}
        >
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20" aria-hidden="true">
            <path d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" />
          </svg>
        </button>
      </div>

      <div className="p-5 space-y-4">
        <div className="space-y-2">
          <Link 
            to={`/products/${product.slug}`}
            className="focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-[var(--bg-primary)] rounded"
          >
            <h3 className="font-bold text-[var(--text-primary)] text-lg leading-tight hover:text-[var(--accent-electric)] transition-colors duration-300 line-clamp-2 group-hover:text-gradient">
              <SearchHighlight 
                text={product.name} 
                searchTerm={query}
                highlightClassName="bg-[var(--accent-electric)]/20 text-[var(--accent-electric)] font-bold px-1 rounded"
              />
            </h3>
          </Link>
          
          <p className="text-sm text-[var(--text-secondary)] line-clamp-2 leading-relaxed">
            <SearchHighlight 
              text={product.description} 
              searchTerm={query}
              highlightClassName="bg-[var(--accent-electric)]/15 text-[var(--accent-electric)] font-medium px-0.5 rounded"
            />
          </p>
        </div>

        <div className="flex items-center justify-between">
          <div className="space-y-1">
            {product.salePrice ? (
              <div className="flex items-baseline space-x-2">
                <span className="text-xl font-bold bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent">
                  ${(Number(product.salePrice) || 0).toFixed(2)}
                </span>
                <span className="text-sm text-[var(--text-secondary)] line-through">
                  ${(Number(product.price) || 0).toFixed(2)}
                </span>
              </div>
            ) : (
              <span className="text-xl font-bold text-[var(--text-primary)]">
                ${(Number(product.price) || 0).toFixed(2)}
              </span>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            {/* Removed star ratings and review count */}
          </div>
        </div>

        <button
          onClick={(e) => handleAddToCartWithLoading(product, e)}
          disabled={product.stock === 0 || isProductInCart || isAddingToCart}
          className={`w-full py-3 px-4 rounded-xl font-semibold transition-all duration-300 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-[var(--bg-primary)] ${
            product.stock === 0
              ? 'bg-white/10 text-[var(--text-secondary)] cursor-not-allowed border border-white/20'
              : isProductInCart
              ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white shadow-lg'
              : 'btn-primary-gradient text-white shadow-lg hover:shadow-xl'
          }`}
          aria-label={
            product.stock === 0 
              ? `${product.name} is out of stock` 
              : isProductInCart 
              ? `${product.name} is already in cart` 
              : `Add ${product.name} to cart for ${formatPrice(product.price)}`
          }
        >
          {product.stock === 0 ? 'Out of Stock' : isProductInCart ? 'Added to Cart ✓' : isAddingToCart ? 'Adding...' : 'Add to Cart'}
        </button>
      </div>
    </article>
    );
  }, (prevProps, nextProps) => {
    // Only re-render if the product itself changes
    return prevProps.product.id === nextProps.product.id && 
           prevProps.product.name === nextProps.product.name &&
           prevProps.product.price === nextProps.product.price &&
           prevProps.product.stock === nextProps.product.stock;
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      <div className="container mx-auto px-4 py-8">
        {/* Modern Header */}
        <div className="mb-8 animate-fade-in-up">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
            <div className="space-y-3">
              <h1 className="text-4xl lg:text-5xl font-bold text-gradient leading-tight">
                {query ? 'Search Results' : category ? `${category} Products` : 'Premium Products'}
              </h1>
              {query && (
                <p className="text-lg text-[var(--text-secondary)]">
                  Searching for <span className="text-[var(--accent-electric)] font-semibold">"{query}"</span>
                </p>
              )}
              {searchResults && (
                <div className="flex items-center space-x-2 text-[var(--text-secondary)] bg-[var(--bg-secondary)]/30 rounded-lg px-4 py-2 border border-white/10">
                  <svg className="w-5 h-5 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                  <span className="font-medium text-[var(--text-primary)]">
                    Found {searchResults.total} {searchResults.total === 1 ? 'product' : 'products'}
                    {category && ` in ${category}`}
                    {query && ` matching "${query}"`}
                  </span>
                </div>
              )}
            </div>
            
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">

              {/* Modern Filter Toggle (Mobile) */}
              <button
                onClick={() => setShowFilters(!showFilters)}
                className="lg:hidden btn-primary-gradient px-6 py-3 rounded-xl font-semibold flex items-center justify-center space-x-2 hover:scale-105 transition-all duration-300"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
                </svg>
                <span>Filters</span>
              </button>
            </div>
          </div>
        </div>

        <div className="flex gap-8">
          {/* Modern Filters Sidebar */}
          <div className={`w-80 flex-shrink-0 ${showFilters ? 'block' : 'hidden lg:block'}`}>
            <FilterSidebar 
              filters={filters}
              onFilterChange={handleFilterChange}
              onClearFilters={handleClearFilters}
            />
          </div>

          {/* Products Grid */}
          <div className="flex-1">
            {products.length === 0 && !isLoading ? (
              <div className="text-center py-20 space-y-8">
                <div className="relative mx-auto w-32 h-32">
                  <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-3xl rotate-12 animate-pulse"></div>
                  <div className="absolute inset-3 bg-[var(--bg-card)] rounded-2xl flex items-center justify-center shadow-xl">
                    <svg className="w-12 h-12 text-[var(--accent-electric)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                    </svg>
                  </div>
                </div>
                <div className="space-y-4">
                  <h3 className="text-2xl font-bold text-[var(--text-primary)]">
                    {query ? `No results for "${query}"` : category ? `No ${category} products found` : 'No products found'}
                  </h3>
                  <p className="text-[var(--text-secondary)] max-w-lg mx-auto leading-relaxed text-lg">
                    {query 
                      ? `We couldn't find any products matching "${query}". Try searching with different keywords or browse our categories.`
                      : category
                      ? `No products are currently available in the ${category} category. Check back soon or explore other categories.`
                      : 'No products match your current filters. Try removing some filters or search for something else.'
                    }
                  </p>
                </div>
                <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
                  <button
                    onClick={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      handleClearFilters();
                    }}
                    className="btn-primary-gradient px-8 py-4 font-semibold hover:scale-105 transition-all duration-300 rounded-xl"
                  >
                    Clear All Filters
                  </button>
                  {query && (
                    <button
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        setSearchParams({});
                        handleClearFilters();
                      }}
                      className="btn-secondary px-8 py-4 font-semibold hover:scale-105 transition-all duration-300 rounded-xl"
                    >
                      Browse All Products
                    </button>
                  )}
                </div>
              </div>
            ) : (
              <>
                {/* Loading indicator that doesn't block content */}
                {isLoading && (
                  <div className="mb-4 flex items-center justify-center space-x-2 py-2">
                    <div className="w-4 h-4 border-2 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
                    <div className="absolute w-4 h-4 border-2 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
                    <span className="text-sm text-[var(--text-secondary)] font-medium">Updating results...</span>
                  </div>
                )}
                
                <div 
                  className={`grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6 transition-opacity duration-300 ${isLoading ? 'opacity-70' : 'opacity-100'}`}
                  role="main"
                  aria-label={`${products.length} products found`}
                  aria-live="polite"
                >
                  {products.map((product, index) => (
                    <div key={product.id} style={{ animationDelay: `${index * 0.1}s` }}>
                      <ProductCardWithState product={product} />
                    </div>
                  ))}
                </div>

                {/* Modern Pagination */}
                {totalPages > 1 && (
                  <div className="mt-12 flex justify-center animate-fade-in-up">
                    <nav className="flex items-center space-x-2">
                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          setCurrentPage(Math.max(1, currentPage - 1));
                        }}
                        disabled={currentPage === 1}
                        className="flex items-center space-x-2 px-4 py-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105"
                      >
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                        </svg>
                        <span className="hidden sm:block font-medium">Previous</span>
                      </button>
                      
                      <div className="flex space-x-1">
                        {[...Array(totalPages)].map((_, i) => (
                          <button
                            key={i + 1}
                            onClick={(e) => {
                              e.preventDefault();
                              e.stopPropagation();
                              setCurrentPage(i + 1);
                            }}
                            className={`w-10 h-10 rounded-xl font-semibold transition-all duration-300 hover:scale-110 ${
                              currentPage === i + 1 
                                ? 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white shadow-lg' 
                                : 'glass border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:border-[var(--accent-electric)]/30'
                            }`}
                          >
                            {i + 1}
                          </button>
                        ))}
                      </div>
                      
                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          setCurrentPage(Math.min(totalPages, currentPage + 1));
                        }}
                        disabled={currentPage === totalPages}
                        className="flex items-center space-x-2 px-4 py-2 glass rounded-xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105"
                      >
                        <span className="hidden sm:block font-medium">Next</span>
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                        </svg>
                      </button>
                    </nav>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductList;