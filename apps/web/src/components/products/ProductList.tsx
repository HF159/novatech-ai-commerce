import React, { useEffect, useState, useMemo, useCallback } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProducts, searchProducts, updateFilters, clearFilters } from '../../store/slices/productsSlice';
import { addToCart } from '../../store/slices/cartSlice';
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
  const { items: cartItems } = useAppSelector((state) => state.cart);
  const { items: wishlistItems } = useAppSelector((state) => state.wishlist);

  const [showFilters, setShowFilters] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);

  const query = searchParams.get('q') || '';
  const category = searchParams.get('category') || '';

  // Memoize search parameters to prevent unnecessary re-renders
  const memoizedSearchParams = useMemo(() => {
    return {
      query: query || undefined,
      filter: {
        ...filters,
        category: category || filters.category,
      } as ProductFilter,
      page: currentPage,
      limit: 12,
    };
  }, [query, category, filters, currentPage]);

  useEffect(() => {
    if (query) {
      dispatch(searchProducts(memoizedSearchParams));
    } else {
      dispatch(fetchProducts(memoizedSearchParams));
    }
  }, [dispatch, query, memoizedSearchParams]);

  const handleFilterChange = useCallback((newFilters: Partial<ProductFilter>) => {
    dispatch(updateFilters(newFilters));
    setCurrentPage(1);
  }, [dispatch]);

  const handleClearFilters = useCallback(() => {
    dispatch(clearFilters());
    setSearchParams({});
    setCurrentPage(1);
  }, [dispatch, setSearchParams]);

  const handleAddToCart = useCallback((product: Product) => {
    dispatch(addToCart({ product, quantity: 1 }));
    dispatch(addToast({
      type: 'success',
      title: 'Added to Cart',
      message: `${product.name} has been added to your cart.`,
    }));
  }, [dispatch]);

  const handleWishlistToggle = useCallback((product: Product) => {
    const isInWishlist = wishlistItems.some(item => item.product.id === product.id);
    
    if (isInWishlist) {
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
  }, [dispatch, wishlistItems]);

  const isInCart = useCallback((productId: string) => {
    return cartItems.some(item => item.product.id === productId);
  }, [cartItems]);

  const isInWishlist = useCallback((productId: string) => {
    return wishlistItems.some(item => item.product.id === productId);
  }, [wishlistItems]);

  const products = searchResults?.products || [];
  const totalPages = searchResults?.totalPages || 1;


  const ProductCard = React.memo(({ product }: { product: Product }) => (
    <article 
      className="group product-card p-0 overflow-hidden animate-fade-in-up hover:scale-[1.02] transition-all duration-500 focus-within:ring-2 focus-within:ring-[var(--accent-electric)] focus-within:ring-offset-2 focus-within:ring-offset-[var(--bg-primary)] rounded-2xl"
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
        
        {/* Premium Badges */}
        <div className="absolute top-3 left-3 space-y-2">
          {product.onSale && (
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-red-500 to-pink-500 text-white shadow-lg animate-pulse-glow">
              <svg className="w-3 h-3 mr-1" fill="currentColor" viewBox="0 0 20 20">
                <path d="M8.433 7.418c.155-.103.346-.196.567-.267v1.698a2.305 2.305 0 01-.567-.267C8.07 8.34 8 8.114 8 8c0-.114.07-.34.433-.582zM11 12.849v-1.698c.22.071.412.164.567.267.364.243.433.468.433.582 0 .114-.07.34-.433.582a2.305 2.305 0 01-.567.267z" />
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a1 1 0 10-2 0v.092a4.535 4.535 0 00-1.676.662C6.602 6.234 6 7.009 6 8c0 .99.602 1.765 1.324 2.246.48.32 1.054.545 1.676.662v1.941c-.391-.127-.68-.317-.843-.504a1 1 0 10-1.51 1.31c.562.649 1.413 1.076 2.353 1.253V15a1 1 0 102 0v-.092a4.535 4.535 0 001.676-.662C13.398 13.766 14 12.991 14 12c0-.99-.602-1.765-1.324-2.246A4.535 4.535 0 0011 9.092V7.151c.391.127.68.317.843.504a1 1 0 101.511-1.31c-.563-.649-1.413-1.076-2.354-1.253V5z" clipRule="evenodd" />
              </svg>
              -{product.discount}%
            </span>
          )}
          {(product as any).newArrival && (
            <span className="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold bg-gradient-to-r from-[var(--accent-neon)] to-green-400 text-black shadow-lg">
              ✨ New
            </span>
          )}
        </div>

        {/* Premium Wishlist Button */}
        <button
          onClick={() => handleWishlistToggle(product)}
          className={`absolute top-3 right-3 p-2.5 rounded-full backdrop-blur-md transition-all duration-300 hover:scale-110 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-transparent ${
            isInWishlist(product.id)
              ? 'bg-gradient-to-r from-pink-500 to-red-500 text-white shadow-lg'
              : 'bg-white/20 text-white hover:bg-white/30 border border-white/30'
          }`}
          aria-label={isInWishlist(product.id) ? `Remove ${product.name} from wishlist` : `Add ${product.name} to wishlist`}
          title={isInWishlist(product.id) ? 'Remove from wishlist' : 'Add to wishlist'}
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
            <div className="flex" role="img" aria-label={`Rating: ${Number(product.rating) || 0} out of 5 stars`}>
              {[...Array(5)].map((_, i) => (
                <svg
                  key={i}
                  className={`w-3 h-3 ${i < Math.floor(Number(product.rating) || 0) ? 'text-yellow-400' : 'text-white/20'}`}
                  fill="currentColor"
                  viewBox="0 0 20 20"
                  aria-hidden="true"
                >
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              ))}
            </div>
            <span className="text-xs text-[var(--text-secondary)] font-medium">
              ({product.reviewCount} reviews)
            </span>
          </div>
        </div>

        <button
          onClick={() => handleAddToCart(product)}
          disabled={product.stock === 0 || isInCart(product.id)}
          className={`w-full py-3 px-4 rounded-xl font-semibold transition-all duration-300 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-[var(--accent-electric)] focus:ring-offset-2 focus:ring-offset-[var(--bg-primary)] ${
            product.stock === 0
              ? 'bg-white/10 text-[var(--text-secondary)] cursor-not-allowed border border-white/20'
              : isInCart(product.id)
              ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white shadow-lg'
              : 'btn-primary-gradient text-white shadow-lg hover:shadow-xl'
          }`}
          aria-label={
            product.stock === 0 
              ? `${product.name} is out of stock` 
              : isInCart(product.id) 
              ? `${product.name} is already in cart` 
              : `Add ${product.name} to cart for ${formatPrice(product.price)}`
          }
        >
          {product.stock === 0 ? 'Out of Stock' : isInCart(product.id) ? 'Added to Cart ✓' : 'Add to Cart'}
        </button>
      </div>
    </article>
  ));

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

              {/* Modern Sort Dropdown */}
              <div className="relative group">
                <select
                  value={filters.sortBy || ''}
                  onChange={(e) => handleFilterChange({ sortBy: e.target.value as any })}
                  className="glass border border-white/20 backdrop-blur-xl rounded-xl pl-12 pr-12 py-3 text-sm font-medium cursor-pointer appearance-none w-full sm:w-auto text-[var(--text-primary)] bg-[var(--bg-secondary)]/80 hover:border-[var(--accent-electric)]/50 focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300 group-hover:scale-105"
                >
                  <option value="" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Sort by</option>
                  <option value="name" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Name A-Z</option>
                  <option value="price" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Price: Low to High</option>
                  <option value="rating" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Highest Rated</option>
                  <option value="newest" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Newest First</option>
                  <option value="bestseller" className="bg-[var(--bg-secondary)] text-[var(--text-primary)]">Best Sellers</option>
                </select>
                <div className="absolute left-4 top-1/2 transform -translate-y-1/2 pointer-events-none">
                  <div className="w-5 h-5 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center group-hover:scale-110 transition-transform duration-300">
                    <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4" />
                    </svg>
                  </div>
                </div>
                <div className="absolute right-4 top-1/2 transform -translate-y-1/2 pointer-events-none">
                  <svg className="w-4 h-4 text-[var(--text-secondary)] group-hover:text-[var(--accent-electric)] transition-colors duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                  </svg>
                </div>
              </div>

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
                    onClick={handleClearFilters}
                    className="btn-primary-gradient px-8 py-4 font-semibold hover:scale-105 transition-all duration-300 rounded-xl"
                  >
                    Clear All Filters
                  </button>
                  {query && (
                    <button
                      onClick={() => {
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
                      <ProductCard product={product} />
                    </div>
                  ))}
                </div>

                {/* Modern Pagination */}
                {totalPages > 1 && (
                  <div className="mt-12 flex justify-center animate-fade-in-up">
                    <nav className="flex items-center space-x-2">
                      <button
                        onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}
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
                            onClick={() => setCurrentPage(i + 1)}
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
                        onClick={() => setCurrentPage(Math.min(totalPages, currentPage + 1))}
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