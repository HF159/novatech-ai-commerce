import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProductById } from '../../store/slices/productsSlice';
import { addToCart } from '../../store/slices/cartSlice';
import { addToWishlist, removeFromWishlist } from '../../store/slices/wishlistSlice';
import { addToast } from '../../store/slices/uiSlice';
import ProductReviews from './ProductReviews';

const ProductDetail: React.FC = () => {
  const { slug } = useParams<{ slug: string }>();
  const dispatch = useAppDispatch();
  const { currentProduct, isLoading } = useAppSelector((state) => state.products);
  const { items: cartItems } = useAppSelector((state) => state.cart);
  const { items: wishlistItems } = useAppSelector((state) => state.wishlist);

  const [selectedImage, setSelectedImage] = useState(0);
  const [quantity, setQuantity] = useState(1);

  useEffect(() => {
    if (slug) {
      dispatch(fetchProductById(slug));
    }
  }, [dispatch, slug]);

  useEffect(() => {
    if (currentProduct) {
      setSelectedImage(0);
      setQuantity(1);
    }
  }, [currentProduct]);

  const handleAddToCart = () => {
    if (!currentProduct) return;
    
    dispatch(addToCart({ product: currentProduct, quantity }));
    dispatch(addToast({
      type: 'success',
      title: 'Added to Cart',
      message: `${currentProduct.name} (${quantity}) has been added to your cart.`,
    }));
  };

  const handleWishlistToggle = () => {
    if (!currentProduct) return;

    const isInWishlist = wishlistItems.some(item => item.product.id === currentProduct.id);
    
    if (isInWishlist) {
      dispatch(removeFromWishlist(currentProduct.id));
      dispatch(addToast({
        type: 'info',
        title: 'Removed from Wishlist',
        message: `${currentProduct.name} has been removed from your wishlist.`,
      }));
    } else {
      dispatch(addToWishlist(currentProduct));
      dispatch(addToast({
        type: 'success',
        title: 'Added to Wishlist',
        message: `${currentProduct.name} has been added to your wishlist.`,
      }));
    }
  };

  const isInCart = () => {
    return currentProduct && cartItems.some(item => item.product.id === currentProduct.id);
  };

  const isInWishlist = () => {
    return currentProduct && wishlistItems.some(item => item.product.id === currentProduct.id);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
        <div className="container mx-auto px-4 py-8">
          <div className="flex flex-col items-center justify-center h-64 space-y-4">
            <div className="relative">
              <div className="w-16 h-16 border-4 border-[var(--accent-electric)]/20 rounded-full animate-spin"></div>
              <div className="absolute top-0 left-0 w-16 h-16 border-4 border-transparent border-t-[var(--accent-electric)] rounded-full animate-spin"></div>
            </div>
            <p className="text-[var(--text-secondary)] font-medium animate-pulse">Loading product details...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!currentProduct) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center py-16 space-y-6">
            <div className="relative mx-auto w-24 h-24">
              <div className="absolute inset-0 bg-gradient-to-br from-red-500/20 to-pink-500/20 rounded-2xl rotate-45"></div>
              <div className="absolute inset-2 bg-[var(--bg-card)] rounded-xl flex items-center justify-center">
                <svg className="w-8 h-8 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
            </div>
            <div className="space-y-2">
              <h1 className="text-3xl font-bold text-[var(--text-primary)]">Product Not Found</h1>
              <p className="text-[var(--text-secondary)] max-w-md mx-auto leading-relaxed">
                Sorry, we couldn't find the product you're looking for. It may have been removed or doesn't exist.
              </p>
            </div>
            <Link 
              to="/products" 
              className="inline-flex items-center space-x-2 btn-primary-gradient px-8 py-4 rounded-xl font-semibold hover:scale-105 transition-all duration-300"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16l-4-4m0 0l4-4m-4 4h18" />
              </svg>
              <span>Back to Products</span>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const currentPrice = currentProduct.salePrice || currentProduct.price;
  const savings = currentProduct.salePrice ? currentProduct.price - currentProduct.salePrice : 0;

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      <div className="container mx-auto px-4 py-8">
        {/* Modern Breadcrumb */}
        <nav className="mb-8 animate-fade-in-up">
          <ol className="flex items-center space-x-2 text-sm">
            <li>
              <Link to="/" className="flex items-center space-x-1 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-colors duration-300">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
                </svg>
                <span>Home</span>
              </Link>
            </li>
            <li className="text-[var(--text-secondary)]">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </li>
            <li>
              <Link to="/products" className="text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-colors duration-300 font-medium">
                Products
              </Link>
            </li>
            <li className="text-[var(--text-secondary)]">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </li>
            <li>
              <Link 
                to={`/products?category=${currentProduct.category}`} 
                className="text-[var(--text-secondary)] hover:text-[var(--accent-electric)] transition-colors duration-300 font-medium"
              >
                {currentProduct.category}
              </Link>
            </li>
            <li className="text-[var(--text-secondary)]">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </li>
            <li className="text-[var(--accent-electric)] font-semibold line-clamp-1">{currentProduct.name}</li>
          </ol>
        </nav>

        <div className="grid lg:grid-cols-2 gap-12 lg:gap-16">
          {/* Premium Product Images */}
          <div className="space-y-6 animate-fade-in-left">
            <div className="relative glass rounded-3xl overflow-hidden border border-white/10 group">
              <img
                src={currentProduct.images[selectedImage] || '/placeholder-product.jpg'}
                alt={currentProduct.name}
                className="w-full h-[500px] object-cover group-hover:scale-105 transition-transform duration-700"
              />
              
              {/* Modern Gradient Overlay */}
              <div className="absolute inset-0 bg-gradient-to-t from-black/20 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              
              {/* Premium Badges */}
              <div className="absolute top-6 left-6 space-y-3">
                {currentProduct.onSale && (
                  <span className="inline-flex items-center px-4 py-2 rounded-full text-sm font-bold bg-gradient-to-r from-red-500 to-pink-500 text-white shadow-lg animate-pulse-glow">
                    <svg className="w-4 h-4 mr-2" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M8.433 7.418c.155-.103.346-.196.567-.267v1.698a2.305 2.305 0 01-.567-.267C8.07 8.34 8 8.114 8 8c0-.114.07-.34.433-.582zM11 12.849v-1.698c.22.071.412.164.567.267.364.243.433.468.433.582 0 .114-.07.34-.433.582a2.305 2.305 0 01-.567.267z" />
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a1 1 0 10-2 0v.092a4.535 4.535 0 00-1.676.662C6.602 6.234 6 7.009 6 8c0 .99.602 1.765 1.324 2.246.48.32 1.054.545 1.676.662v1.941c-.391-.127-.68-.317-.843-.504a1 1 0 10-1.51 1.31c.562.649 1.413 1.076 2.353 1.253V15a1 1 0 102 0v-.092a4.535 4.535 0 001.676-.662C13.398 13.766 14 12.991 14 12c0-.99-.602-1.765-1.324-2.246A4.535 4.535 0 0011 9.092V7.151c.391.127.68.317.843.504a1 1 0 101.511-1.31c-.563-.649-1.413-1.076-2.354-1.253V5z" clipRule="evenodd" />
                    </svg>
                    -{currentProduct.discount}% OFF
                  </span>
                )}
                {(currentProduct as any).newArrival && (
                  <span className="inline-flex items-center px-4 py-2 rounded-full text-sm font-bold bg-gradient-to-r from-[var(--accent-neon)] to-green-400 text-black shadow-lg">
                    ✨ New Arrival
                  </span>
                )}
                {(currentProduct as any).bestSeller && (
                  <span className="inline-flex items-center px-4 py-2 rounded-full text-sm font-bold bg-gradient-to-r from-blue-500 to-[var(--accent-electric)] text-white shadow-lg">
                    🏆 Best Seller
                  </span>
                )}
              </div>
            </div>

            {/* Modern Image Thumbnails */}
            {currentProduct.images.length > 1 && (
              <div className="flex space-x-3 overflow-x-auto scrollbar-hide">
                {currentProduct.images.map((image, index) => (
                  <button
                    key={index}
                    onClick={() => setSelectedImage(index)}
                    className={`group flex-shrink-0 w-24 h-24 rounded-2xl overflow-hidden transition-all duration-300 hover:scale-105 ${
                      selectedImage === index 
                        ? 'ring-3 ring-[var(--accent-electric)] ring-offset-2 ring-offset-[var(--bg-primary)] shadow-lg' 
                        : 'ring-2 ring-white/20 hover:ring-[var(--accent-electric)]/50'
                    }`}
                  >
                    <img
                      src={image}
                      alt={`${currentProduct.name} ${index + 1}`}
                      className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Premium Product Info */}
          <div className="space-y-8 animate-fade-in-right">
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-2 h-2 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full"></div>
                  <span className="text-sm font-bold text-gradient uppercase tracking-wider">{currentProduct.brand}</span>
                </div>
                <button
                  onClick={handleWishlistToggle}
                  className={`group p-3 rounded-2xl backdrop-blur-md transition-all duration-300 hover:scale-110 ${
                    isInWishlist() 
                      ? 'bg-gradient-to-r from-pink-500 to-red-500 text-white shadow-lg animate-pulse-glow' 
                      : 'glass border border-white/20 text-[var(--text-secondary)] hover:text-red-400 hover:border-red-400/30'
                  }`}
                >
                  <svg className="w-6 h-6 transition-transform duration-300 group-hover:scale-110" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" />
                  </svg>
                </button>
              </div>
              
              <h1 className="text-4xl lg:text-5xl font-bold text-[var(--text-primary)] leading-tight">{currentProduct.name}</h1>
            
            {/* Rating */}
            <div className="flex items-center space-x-2 mb-4">
              <div className="flex text-yellow-400">
                {[...Array(5)].map((_, i) => (
                  <svg
                    key={i}
                    className={`w-5 h-5 ${i < Math.floor(currentProduct.rating) ? 'text-yellow-400' : 'text-gray-300'}`}
                    fill="currentColor"
                    viewBox="0 0 20 20"
                  >
                    <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                  </svg>
                ))}
              </div>
              <span className="text-gray-600">
                {(Number(currentProduct.rating) || 0).toFixed(1)} ({currentProduct.reviewCount || 0} reviews)
              </span>
            </div>

            {/* Price */}
            <div className="mb-6">
              <div className="flex items-center space-x-3">
                <span className="text-3xl font-bold text-gray-900">
                  ${(Number(currentPrice) || 0).toFixed(2)}
                </span>
                {currentProduct.salePrice && (
                  <>
                    <span className="text-xl text-gray-500 line-through">
                      ${(Number(currentProduct.price) || 0).toFixed(2)}
                    </span>
                    <span className="bg-red-100 text-red-800 text-sm px-2 py-1 rounded">
                      Save ${(Number(savings) || 0).toFixed(2)}
                    </span>
                  </>
                )}
              </div>
            </div>

            {/* Stock Status */}
            <div className="mb-6">
              {currentProduct.stock > 0 ? (
                <div className="flex items-center text-green-600">
                  <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                  </svg>
                  In Stock ({currentProduct.stock} available)
                </div>
              ) : (
                <div className="flex items-center text-red-600">
                  <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                  </svg>
                  Out of Stock
                </div>
              )}
            </div>
          </div>

          {/* Description */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Description</h3>
            <p className="text-gray-700 leading-relaxed">{currentProduct.description}</p>
          </div>

          {/* Quantity and Add to Cart */}
          <div className="space-y-4">
            <div className="flex items-center space-x-4">
              <label htmlFor="quantity" className="text-sm font-medium text-gray-700">
                Quantity:
              </label>
              <div className="flex items-center border border-gray-300 rounded-md">
                <button
                  onClick={() => setQuantity(Math.max(1, quantity - 1))}
                  className="px-3 py-2 text-gray-600 hover:text-gray-800"
                >
                  -
                </button>
                <input
                  id="quantity"
                  type="number"
                  min="1"
                  max={currentProduct.stock}
                  value={quantity}
                  onChange={(e) => setQuantity(Math.min(currentProduct.stock, Math.max(1, parseInt(e.target.value) || 1)))}
                  className="w-16 px-3 py-2 text-center border-x border-gray-300 focus:outline-none"
                />
                <button
                  onClick={() => setQuantity(Math.min(currentProduct.stock, quantity + 1))}
                  className="px-3 py-2 text-gray-600 hover:text-gray-800"
                  disabled={quantity >= currentProduct.stock}
                >
                  +
                </button>
              </div>
            </div>

            <div className="flex space-x-4">
              <button
                onClick={handleAddToCart}
                disabled={currentProduct.stock === 0 || !!isInCart()}
                className={`flex-1 py-3 px-6 rounded-md font-medium transition-colors ${
                  !(currentProduct.stock > 0)
                    ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                    : isInCart()
                    ? 'bg-green-600 text-white'
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
              >
                {currentProduct.stock === 0 ? 'Out of Stock' : isInCart() ? 'Added to Cart' : 'Add to Cart'}
              </button>
              
              <button
                onClick={handleWishlistToggle}
                className="px-4 py-3 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 transition-colors"
              >
                {isInWishlist() ? 'Remove from Wishlist' : 'Add to Wishlist'}
              </button>
            </div>
          </div>

          {/* Shipping Info */}
          {(currentProduct as any).shippingInfo && (
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="font-medium text-gray-900 mb-2">Shipping Information</h4>
              <div className="space-y-1 text-sm text-gray-600">
                {(currentProduct as any).shippingInfo.freeShipping && (
                  <div className="flex items-center">
                    <svg className="w-4 h-4 mr-2 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                    Free shipping
                  </div>
                )}
                {(currentProduct as any).shippingInfo.estimatedDelivery && (
                  <div>Estimated delivery: {(currentProduct as any).shippingInfo.estimatedDelivery}</div>
                )}
              </div>
            </div>
          )}

          {/* Product Tags */}
          {currentProduct.tags && currentProduct.tags.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Tags</h4>
              <div className="flex flex-wrap gap-2">
                {currentProduct.tags.map((tag) => (
                  <span
                    key={tag}
                    className="bg-gray-100 text-gray-700 text-sm px-3 py-1 rounded-full"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

        {/* Premium Specifications */}
        {currentProduct.specifications && Object.keys(currentProduct.specifications || {}).length > 0 && (
          <div className="mt-12 animate-fade-in-up">
            <h3 className="text-3xl font-bold text-[var(--text-primary)] mb-8 flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center">
                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <span>Technical Specifications</span>
            </h3>
            <div className="glass rounded-3xl border border-white/10 overflow-hidden backdrop-blur-xl">
              <div className="divide-y divide-white/10">
                {Object.entries(currentProduct.specifications || {}).map(([key, value]) => (
                  <div
                    key={key}
                    className="group grid grid-cols-1 md:grid-cols-3 gap-4 px-8 py-6 hover:bg-white/5 transition-all duration-300"
                  >
                    <div className="md:col-span-1">
                      <dt className="font-bold text-[var(--text-primary)] text-lg group-hover:text-[var(--accent-electric)] transition-colors duration-300">
                        {key}
                      </dt>
                    </div>
                    <div className="md:col-span-2">
                      <dd className="text-[var(--text-secondary)] font-medium text-lg">
                        {value}
                      </dd>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Premium Reviews Section Placeholder */}
        <div className="mt-16 animate-fade-in-up">
          <h3 className="text-3xl font-bold text-[var(--text-primary)] mb-8 flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-yellow-500/20 to-orange-500/20 rounded-2xl flex items-center justify-center">
              <svg className="w-5 h-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
              </svg>
            </div>
            <span>Customer Reviews</span>
          </h3>
          <div className="glass rounded-3xl p-12 text-center border border-white/10 space-y-6">
            <div className="relative mx-auto w-20 h-20">
              <div className="absolute inset-0 bg-gradient-to-br from-yellow-500/20 to-orange-500/20 rounded-2xl rotate-45"></div>
              <div className="absolute inset-2 bg-[var(--bg-card)] rounded-xl flex items-center justify-center">
                <svg className="w-8 h-8 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              </div>
            </div>
            <div className="space-y-2">
              <h4 className="text-xl font-bold text-[var(--text-primary)]">Reviews Coming Soon</h4>
              <p className="text-[var(--text-secondary)] max-w-md mx-auto leading-relaxed">
                We're working on bringing you authentic customer reviews and ratings. Stay tuned for this exciting feature!
              </p>
            </div>
          </div>
        </div>

        {/* Premium Reviews Section */}
        <div className="mt-16 animate-fade-in-up">
          <ProductReviews productId={currentProduct.id} />
        </div>

        {/* Premium Related Products Placeholder */}
        <div className="mt-16 animate-fade-in-up">
          <h3 className="text-3xl font-bold text-[var(--text-primary)] mb-8 flex items-center space-x-3">
            <div className="w-10 h-10 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-2xl flex items-center justify-center">
              <svg className="w-5 h-5 text-[var(--accent-purple)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <span>You Might Also Like</span>
          </h3>
          <div className="glass rounded-3xl p-12 text-center border border-white/10 space-y-6">
            <div className="relative mx-auto w-20 h-20">
              <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-2xl rotate-45"></div>
              <div className="absolute inset-2 bg-[var(--bg-card)] rounded-xl flex items-center justify-center">
                <svg className="w-8 h-8 text-[var(--accent-purple)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
            </div>
            <div className="space-y-2">
              <h4 className="text-xl font-bold text-[var(--text-primary)]">Related Products Coming Soon</h4>
              <p className="text-[var(--text-secondary)] max-w-md mx-auto leading-relaxed">
                We're developing smart recommendations to help you discover products that perfectly complement your selection.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductDetail;