/**
 * Product Recommendations Component
 * 
 * Displays AI-generated product recommendations within chat messages
 * Features: product cards, quick actions, and smooth animations
 */

import React from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { addToCartHybrid } from '../../store/slices/cartSlice';
import { addToWishlist } from '../../store/slices/wishlistSlice';

interface Product {
  product_id: string;
  name: string;
  price: number;
  original_price?: number;
  discount?: number;
  rating?: number;
  review_count?: number;
  image?: string;
  category?: string;
  brand?: string;
  description?: string;
  recommendation_score?: number;
  reason?: string;
  availability?: string;
  features?: string[];
}

interface ProductRecommendationsProps {
  recommendations: Product[];
  className?: string;
  maxDisplay?: number;
}

export const ProductRecommendations: React.FC<ProductRecommendationsProps> = ({
  recommendations,
  className = '',
  maxDisplay = 3
}) => {
  const navigate = useNavigate();
  const dispatch = useDispatch();

  if (!recommendations || recommendations.length === 0) {
    return null;
  }

  const displayedProducts = recommendations.slice(0, maxDisplay);

  /**
   * Handle product click - navigate to product detail
   */
  const handleProductClick = (productId: string) => {
    navigate(`/products/${productId}`);
  };

  /**
   * Handle add to cart
   */
  const handleAddToCart = (e: React.MouseEvent, product: Product) => {
    e.stopPropagation();
    
    const productData = {
      id: product.product_id,
      name: product.name,
      price: product.price,
      images: product.image ? [product.image] : [],
      category: product.category || '',
      description: product.description || '',
      stock: 1,
      rating: product.rating || 0,
      reviewCount: product.review_count || 0,
      discount: product.discount || 0,
      onSale: !!product.discount,
      tags: product.features || [],
      brand: product.brand || '',
      sku: product.product_id,
      slug: product.name.toLowerCase().replace(/\s+/g, '-'),
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString()
    };

    dispatch(addToCartHybrid({ product: productData, quantity: 1 }) as any);
  };

  /**
   * Handle add to wishlist
   */
  const handleAddToWishlist = (e: React.MouseEvent, product: Product) => {
    e.stopPropagation();
    
    const productData = {
      id: product.product_id,
      name: product.name,
      price: product.price,
      images: product.image ? [product.image] : [],
      category: product.category || '',
      description: product.description || '',
      stock: 1,
      rating: product.rating || 0,
      reviewCount: product.review_count || 0,
      discount: product.discount || 0,
      onSale: !!product.discount,
      tags: product.features || [],
      brand: product.brand || '',
      sku: product.product_id,
      slug: product.name.toLowerCase().replace(/\s+/g, '-'),
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString()
    };

    dispatch(addToWishlist(productData));
  };

  /**
   * Format price display
   */
  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(price);
  };

  /**
   * Calculate discount percentage
   */
  const getDiscountPercentage = (price: number, originalPrice?: number) => {
    if (!originalPrice || originalPrice <= price) return null;
    return Math.round(((originalPrice - price) / originalPrice) * 100);
  };

  /**
   * Render star rating
   */
  const renderStarRating = (rating?: number) => {
    if (!rating) return null;

    const stars = [];
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 >= 0.5;

    for (let i = 0; i < 5; i++) {
      if (i < fullStars) {
        stars.push(
          <svg key={i} className="w-3 h-3 text-yellow-400 fill-current" viewBox="0 0 20 20">
            <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
          </svg>
        );
      } else if (i === fullStars && hasHalfStar) {
        stars.push(
          <svg key={i} className="w-3 h-3 text-yellow-400" viewBox="0 0 20 20">
            <defs>
              <linearGradient id="half-star">
                <stop offset="50%" stopColor="currentColor" />
                <stop offset="50%" stopColor="transparent" />
              </linearGradient>
            </defs>
            <path fill="url(#half-star)" d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
          </svg>
        );
      } else {
        stars.push(
          <svg key={i} className="w-3 h-3 text-gray-300" viewBox="0 0 20 20">
            <path fill="currentColor" d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
          </svg>
        );
      }
    }

    return (
      <div className="flex items-center space-x-1">
        <div className="flex">{stars}</div>
        <span className="text-xs text-gray-500">({rating})</span>
      </div>
    );
  };

  return (
    <motion.div 
      className={`bg-gradient-to-br from-blue-50/80 via-purple-50/60 to-pink-50/80 backdrop-blur-sm rounded-xl p-5 border border-white/50 shadow-lg ${className}`}
      initial={{ opacity: 0, y: 20, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
    >
      {/* Header */}
      <motion.div 
        className="flex items-center space-x-3 mb-4"
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
      >
        <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center shadow-lg">
          <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
          </svg>
        </div>
        <div>
          <h4 className="font-semibold text-gray-800 text-base">
            AI Recommendations ✨
          </h4>
          <p className="text-xs text-gray-600 mt-0.5">
            Personalized picks just for you
          </p>
        </div>
      </motion.div>

      {/* Products Grid */}
      <div className="grid gap-4">
        {displayedProducts.map((product, index) => {
          const discountPercentage = getDiscountPercentage(product.price, product.original_price);
          
          return (
            <motion.div
              key={product.product_id}
              className="bg-white/80 backdrop-blur-sm rounded-xl border border-white/60 overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer group"
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.4, delay: index * 0.1, ease: "easeOut" }}
              whileHover={{ 
                scale: 1.02,
                boxShadow: "0 20px 40px -12px rgba(0, 0, 0, 0.15)"
              }}
              onClick={() => handleProductClick(product.product_id)}
            >
              {/* Hover Gradient Overlay */}
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 to-purple-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none" />
              
              <div className="flex p-4 space-x-4 relative">
                {/* Product Image */}
                <div className="flex-shrink-0">
                  <div className="w-18 h-18 bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl overflow-hidden shadow-md relative">
                    {product.image ? (
                      <img
                        src={product.image}
                        alt={product.name}
                        className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-110"
                        loading="lazy"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-gray-400">
                        <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                      </div>
                    )}
                    
                    {/* Discount Badge */}
                    {discountPercentage && (
                      <div className="absolute -top-2 -right-2 bg-gradient-to-r from-red-500 to-pink-500 text-white text-xs font-bold px-2 py-1 rounded-full shadow-lg">
                        -{discountPercentage}%
                      </div>
                    )}
                  </div>
                </div>

                {/* Product Info */}
                <div className="flex-1 min-w-0">
                  {/* Product Name */}
                  <h5 className="font-semibold text-gray-800 text-sm truncate mb-1 group-hover:text-blue-600 transition-colors">
                    {product.name}
                  </h5>

                  {/* Brand/Category */}
                  {(product.brand || product.category) && (
                    <p className="text-xs text-gray-500 mb-2">
                      {product.brand && product.category 
                        ? `${product.brand} • ${product.category}`
                        : product.brand || product.category
                      }
                    </p>
                  )}

                  {/* Rating */}
                  {product.rating && (
                    <div className="mb-2">
                      {renderStarRating(product.rating)}
                    </div>
                  )}

                  {/* Price */}
                  <div className="flex items-center space-x-2 mb-2">
                    <span className="font-bold text-gray-900 text-base">
                      {formatPrice(product.price)}
                    </span>
                    
                    {product.original_price && product.original_price > product.price && (
                      <span className="text-xs text-gray-500 line-through">
                        {formatPrice(product.original_price)}
                      </span>
                    )}
                  </div>

                  {/* Recommendation Reason */}
                  {product.reason && (
                    <div className="bg-blue-50 border border-blue-100 rounded-lg p-2 mt-2">
                      <p className="text-xs text-blue-700 font-medium">
                        💡 {product.reason}
                      </p>
                    </div>
                  )}
                </div>

                {/* Action Buttons */}
                <div className="flex flex-col space-y-2">
                  <motion.button
                    onClick={(e) => handleAddToCart(e, product)}
                    className="p-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-md hover:shadow-lg"
                    title="Add to cart"
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.5 5M7 13l-2.5 5m0 0h14M7 13h10m-6 7a1 1 0 100-2 1 1 0 000 2zm8 0a1 1 0 100-2 1 1 0 000 2z" />
                    </svg>
                  </motion.button>
                  
                  <motion.button
                    onClick={(e) => handleAddToWishlist(e, product)}
                    className="p-2 bg-white/60 backdrop-blur-sm text-gray-600 rounded-lg hover:bg-white/80 transition-all duration-200 shadow-md hover:shadow-lg border border-white/50"
                    title="Add to wishlist"
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                    </svg>
                  </motion.button>
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {/* View More */}
      {recommendations.length > maxDisplay && (
        <motion.div 
          className="mt-5 text-center"
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.5 }}
        >
          <motion.button
            onClick={() => navigate('/products')}
            className="inline-flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white text-sm font-medium rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all duration-200 shadow-md hover:shadow-lg"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <span>View {recommendations.length - maxDisplay} more recommendations</span>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
            </svg>
          </motion.button>
        </motion.div>
      )}
    </motion.div>
  );
};

export default ProductRecommendations;