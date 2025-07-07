import { memo, useCallback } from 'react';
import { useAppDispatch } from '../../../store';
import { addToCart } from '../../../store/slices/cartSlice';
import { addToWishlist } from '../../../store/slices/wishlistSlice';
import type { ProductRecommendation } from '../../../services/websocketService';

interface ProductRecommendationsProps {
  products: ProductRecommendation[];
}

const ProductRecommendations = memo(({ products }: ProductRecommendationsProps) => {
  const dispatch = useAppDispatch();

  const handleAddToCart = useCallback(async (product: ProductRecommendation) => {
    try {
      // Convert the recommendation to Product format for cart
      const productForCart = {
        id: product.product_id,
        name: product.name,
        slug: product.slug || product.product_id,
        description: product.reason || `${product.name} - AI recommended`,
        price: product.price,
        originalPrice: product.price,
        images: [product.image_url || product.image || '/placeholder-image.jpg'],
        category: product.category || 'Electronics',
        brand: 'Brand', // Default brand
        stock: product.in_stock === false ? 0 : 10, // Default stock
        rating: product.rating || 0,
        reviewCount: 0,
        sku: product.product_id,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        isActive: true,
      };

      await dispatch(addToCart({ product: productForCart, quantity: 1 })).unwrap();
    } catch (error) {
      // Error handled silently - could integrate with toast notifications
    }
  }, [dispatch]);

  const handleAddToWishlist = useCallback(async (product: ProductRecommendation) => {
    try {
      // Convert the recommendation to Product format for wishlist
      const productForWishlist = {
        id: product.product_id,
        name: product.name,
        slug: product.slug || product.product_id,
        description: product.reason || `${product.name} - AI recommended`,
        price: product.price,
        originalPrice: product.price,
        images: [product.image_url || product.image || '/placeholder-image.jpg'],
        category: product.category || 'Electronics',
        brand: 'Brand', // Default brand
        stock: product.in_stock === false ? 0 : 10, // Default stock
        rating: product.rating || 0,
        reviewCount: 0,
        sku: product.product_id,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        isActive: true,
      };

      await dispatch(addToWishlist(productForWishlist)).unwrap();
    } catch (error) {
      // Error handled silently - could integrate with toast notifications
    }
  }, [dispatch]);

  const handleViewDetails = useCallback((product: ProductRecommendation) => {
    // Navigate to product page
    const productUrl = product.slug 
      ? `/products/${product.slug}` 
      : `/products/${product.product_id}`;
    
    // Use React Router navigation without page refresh
    window.history.pushState({}, '', productUrl);
    window.dispatchEvent(new PopStateEvent('popstate'));
  }, []);

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(price);
  };

  const renderStars = (rating: number) => {
    if (!rating) return null;
    
    return (
      <div className="flex items-center space-x-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <svg
            key={star}
            className={`w-3 h-3 ${
              star <= rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
            }`}
            viewBox="0 0 20 20"
          >
            <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
          </svg>
        ))}
        <span className="text-xs text-[var(--text-secondary)] ml-1">
          {rating.toFixed(1)}
        </span>
      </div>
    );
  };

  if (!products || products.length === 0) {
    return null;
  }

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="text-xs text-[var(--text-muted)] font-medium uppercase tracking-wide">
        Recommended Products
      </div>

      {/* Products grid */}
      <div className={`grid gap-3 ${products.length === 1 ? 'grid-cols-1' : 'grid-cols-1 sm:grid-cols-2'}`}>
        {products.map((product) => (
          <div
            key={product.product_id}
            className="bg-[var(--bg-card)] border border-[var(--border-primary)] rounded-xl p-3 hover:border-[var(--accent-electric)]/50 transition-all duration-200 hover:shadow-lg group"
          >
            {/* Product image */}
            <div className="relative mb-3">
              <img
                src={product.image_url || product.image || '/placeholder-image.jpg'}
                alt={product.name}
                className="w-full h-32 object-cover rounded-lg bg-gray-100"
                onError={(e) => {
                  // Fallback to placeholder if image fails to load
                  (e.target as HTMLImageElement).src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDIwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik03NS4wIDc1LjBIMTI1LjBWMTI1LjBINzUuMFY3NS4wWiIgZmlsbD0iI0Q1RDhEQyIvPgo8L3N2Zz4K';
                }}
              />
              
              {/* Stock indicator */}
              {product.in_stock === false && (
                <div className="absolute top-2 right-2 bg-red-500 text-white text-xs px-2 py-1 rounded-full">
                  Out of Stock
                </div>
              )}
            </div>

            {/* Product info */}
            <div className="space-y-2">
              {/* Name and category */}
              <div>
                <h4 className="text-sm font-medium text-[var(--text-primary)] line-clamp-2 group-hover:text-[var(--accent-electric)] transition-colors duration-200">
                  {product.name}
                </h4>
                {product.category && (
                  <p className="text-xs text-[var(--text-muted)] mt-1">
                    {product.category}
                  </p>
                )}
              </div>

              {/* Rating */}
              {product.rating && renderStars(product.rating)}

              {/* Price */}
              <div className="flex items-center justify-between">
                <span className="text-lg font-bold text-[var(--accent-electric)]">
                  {formatPrice(product.price)}
                </span>
              </div>

              {/* AI reason */}
              {product.reason && (
                <p className="text-xs text-[var(--text-secondary)] bg-[var(--accent-electric)]/5 rounded-lg p-2 border-l-2 border-[var(--accent-electric)]/30">
                  💡 {product.reason}
                </p>
              )}

              {/* Action buttons */}
              <div className="flex space-x-2 pt-2">
                <button
                  onClick={() => handleAddToCart(product)}
                  disabled={product.in_stock === false}
                  className="flex-1 bg-[var(--accent-electric)] hover:bg-[var(--accent-electric)]/80 disabled:bg-gray-400 disabled:cursor-not-allowed text-white text-xs font-medium py-2 px-3 rounded-lg transition-colors duration-200"
                >
                  {product.in_stock === false ? 'Out of Stock' : 'Add to Cart'}
                </button>
                
                <button
                  onClick={() => handleAddToWishlist(product)}
                  className="p-2 border border-[var(--border-primary)] hover:border-[var(--accent-electric)] rounded-lg transition-colors duration-200 group"
                  aria-label="Add to wishlist"
                >
                  <svg className="w-4 h-4 text-[var(--text-secondary)] group-hover:text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                  </svg>
                </button>
                
                <button
                  onClick={() => handleViewDetails(product)}
                  className="p-2 border border-[var(--border-primary)] hover:border-[var(--accent-electric)] rounded-lg transition-colors duration-200 group"
                  aria-label="View details"
                >
                  <svg className="w-4 h-4 text-[var(--text-secondary)] group-hover:text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
});

ProductRecommendations.displayName = 'ProductRecommendations';

export default ProductRecommendations;