import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { fetchProductById } from '../../store/slices/productsSlice';
import { addToCartHybrid } from '../../store/slices/cartSlice';
import { addToWishlist, removeFromWishlist } from '../../store/slices/wishlistSlice';
import { addToast } from '../../store/slices/uiSlice';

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

  const handleAddToCart = (product: any, qty: number, event?: React.MouseEvent) => {
    // Prevent default event bubbling that might cause page refresh
    event?.preventDefault?.();
    event?.stopPropagation?.();
    
    dispatch(addToCartHybrid({ product, quantity: qty }));
    dispatch(addToast({
      type: 'success',
      title: 'Added to Cart',
      message: `${product.name} (${qty}) has been added to your cart.`,
    }));
  };

  const handleWishlistToggle = (product: any, event?: React.MouseEvent) => {
    // Prevent default event bubbling that might cause page refresh
    event?.preventDefault?.();
    event?.stopPropagation?.();
    
    const isCurrentlyInWishlist = wishlistItems.some(item => item.product.id === product.id);
    
    if (isCurrentlyInWishlist) {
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
  };

  const isInCart = (productId: string) => {
    return cartItems.some(item => item.product.id === productId);
  };

  const isInWishlist = (productId: string) => {
    return wishlistItems.some(item => item.product.id === productId);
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
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)] relative overflow-hidden">
      {/* Animated Background Elements */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-gradient-to-br from-[var(--accent-electric)]/5 to-[var(--accent-purple)]/5 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-gradient-to-br from-[var(--accent-pink)]/5 to-[var(--accent-neon)]/5 rounded-full blur-3xl animate-pulse" style={{animationDelay: '2s'}}></div>
      </div>
      
      <div className="container mx-auto px-4 py-12 relative z-10">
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

        {/* Enhanced Product Container */}
        <div className="grid lg:grid-cols-5 gap-12 lg:gap-16">
          {/* Premium Product Images */}
          <div className="lg:col-span-2 space-y-6 animate-fade-in-left">
            {/* Main Product Image */}
            <div className="relative group">
              <div className="glass rounded-[2rem] overflow-hidden border border-white/20 shadow-2xl backdrop-blur-xl">
                <div className="aspect-[4/3] relative">
                  <img
                    src={currentProduct.images[selectedImage] || '/placeholder-product.jpg'}
                    alt={currentProduct.name}
                    className="w-full h-full object-cover group-hover:scale-110 transition-all duration-1000 ease-out"
                  />
                  
                  {/* Enhanced Gradient Overlay */}
                  <div className="absolute inset-0 bg-gradient-to-br from-black/10 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-700"></div>
                  
                  {/* Floating Action Buttons */}
                  <div className="absolute top-6 right-6">
                    <button
                      onClick={(e) => handleWishlistToggle(currentProduct, e)}
                      className={`group/heart p-4 rounded-2xl backdrop-blur-xl transition-all duration-300 hover:scale-110 shadow-lg ${
                        isInWishlist(currentProduct.id) 
                          ? 'bg-gradient-to-r from-pink-500/90 to-red-500/90 text-white' 
                          : 'bg-white/10 border border-white/20 text-white hover:bg-white/20'
                      }`}
                    >
                      <svg className="w-6 h-6 transition-transform duration-300 group-hover/heart:scale-125" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" />
                      </svg>
                    </button>
                  </div>
                  
                  {/* Premium Badges */}
                  <div className="absolute top-6 left-6 space-y-3">
                    {(currentProduct as any).newArrival && (
                      <span className="inline-flex items-center px-4 py-2 rounded-full text-sm font-bold bg-gradient-to-r from-emerald-400 to-cyan-400 text-black shadow-lg backdrop-blur-sm animate-pulse">
                        ✨ New Arrival
                      </span>
                    )}
                    {(currentProduct as any).bestSeller && (
                      <span className="inline-flex items-center px-4 py-2 rounded-full text-sm font-bold bg-gradient-to-r from-amber-400 to-orange-400 text-black shadow-lg backdrop-blur-sm">
                        🏆 Best Seller
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Enhanced Image Thumbnails */}
            {currentProduct.images.length > 1 && (
              <div className="flex space-x-3 overflow-x-auto scrollbar-hide pb-2">
                {currentProduct.images.map((image, index) => (
                  <button
                    key={index}
                    onClick={() => setSelectedImage(index)}
                    className={`group flex-shrink-0 w-16 h-16 rounded-lg overflow-hidden transition-all duration-300 hover:scale-110 ${
                      selectedImage === index 
                        ? 'ring-2 ring-[var(--accent-electric)] ring-offset-1 ring-offset-[var(--bg-primary)] shadow-lg transform scale-105' 
                        : 'ring-1 ring-white/20 hover:ring-[var(--accent-electric)]/60 opacity-70 hover:opacity-100'
                    }`}
                  >
                    <img
                      src={image}
                      alt={`${currentProduct.name} ${index + 1}`}
                      className="w-full h-full object-cover transition-transform duration-300"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Enhanced Product Info */}
          <div className="lg:col-span-3 space-y-5 animate-fade-in-right">
            {/* Product Header */}
            <div className="space-y-3">
              <h1 className="text-3xl lg:text-4xl font-bold text-[var(--text-primary)] leading-tight">
                {currentProduct.name}
              </h1>
              
              {/* Enhanced Category Badge */}
              <div className="inline-flex items-center space-x-2">
                <div className="w-1.5 h-1.5 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-full animate-pulse"></div>
                <span className="text-xs font-semibold text-[var(--accent-electric)] uppercase tracking-wider">
                  {currentProduct.category}
                </span>
              </div>

            {/* Enhanced Price Section */}
            <div className="glass rounded-xl p-4 border border-white/20 backdrop-blur-xl">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Price</p>
                  <div className="flex items-baseline space-x-3">
                    <span className="text-2xl font-bold bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] bg-clip-text text-transparent">
                      ${(Number(currentPrice) || 0).toFixed(2)}
                    </span>
                    {currentProduct.salePrice && (
                      <>
                        <span className="text-lg text-[var(--text-secondary)] line-through opacity-60">
                          ${(Number(currentProduct.price) || 0).toFixed(2)}
                        </span>
                        <span className="bg-green-500/20 text-green-400 text-xs px-2 py-1 rounded-full border border-green-500/30 font-semibold">
                          Save ${(Number(savings) || 0).toFixed(2)}
                        </span>
                      </>
                    )}
                  </div>
                </div>
                
                {/* Currency Symbol Design */}
                <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-xl flex items-center justify-center">
                  <span className="text-lg font-bold text-[var(--accent-electric)]">$</span>
                </div>
              </div>
            </div>

            {/* Enhanced Stock Status */}
            <div className={`glass rounded-xl p-3 border backdrop-blur-xl ${
              currentProduct.stock > 0 
                ? 'border-green-500/30 bg-green-500/10' 
                : 'border-red-500/30 bg-red-500/10'
            }`}>
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <p className="text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">Availability</p>
                  {currentProduct.stock > 0 ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                      <span className="text-sm font-semibold text-green-400">
                        In Stock
                      </span>
                      <span className="text-[var(--text-secondary)] text-xs">
                        ({currentProduct.stock} units)
                      </span>
                    </div>
                  ) : (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                      <span className="text-sm font-semibold text-red-400">
                        Out of Stock
                      </span>
                    </div>
                  )}
                </div>
                
                {/* Stock Icon */}
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                  currentProduct.stock > 0 
                    ? 'bg-green-500/20' 
                    : 'bg-red-500/20'
                }`}>
                  <svg className={`w-5 h-5 ${
                    currentProduct.stock > 0 ? 'text-green-400' : 'text-red-400'
                  }`} fill="currentColor" viewBox="0 0 20 20">
                    {currentProduct.stock > 0 ? (
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    ) : (
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                    )}
                  </svg>
                </div>
              </div>
            </div>
          </div>

          {/* Enhanced Description */}
          <div className="glass rounded-xl p-4 border border-white/20 backdrop-blur-xl">
            <div className="flex items-center space-x-2 mb-3">
              <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-purple)]/20 to-[var(--accent-pink)]/20 rounded-lg flex items-center justify-center">
                <svg className="w-4 h-4 text-[var(--accent-purple)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <h3 className="text-sm font-bold text-[var(--text-primary)]">Description</h3>
            </div>
            <p className="text-[var(--text-secondary)] leading-relaxed text-sm">{currentProduct.description}</p>
          </div>

          {/* Enhanced Quantity and Purchase Section */}
          <div className="space-y-4">
            {/* Quantity Selector */}
            <div className="glass rounded-xl p-4 border border-white/20 backdrop-blur-xl">
              <div className="flex items-center justify-between">
                <div className="space-y-1">
                  <label htmlFor="quantity" className="text-xs font-medium text-[var(--text-secondary)] uppercase tracking-wider">
                    Quantity
                  </label>
                  <div className="flex items-center space-x-3">
                    <div className="flex items-center border border-white/30 rounded-lg bg-white/5 backdrop-blur-sm overflow-hidden">
                      <button
                        onClick={() => setQuantity(Math.max(1, quantity - 1))}
                        className="p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10 transition-all duration-200"
                      >
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" />
                        </svg>
                      </button>
                      <input
                        id="quantity"
                        type="number"
                        min="1"
                        max={currentProduct.stock}
                        value={quantity}
                        onChange={(e) => setQuantity(Math.min(currentProduct.stock, Math.max(1, parseInt(e.target.value) || 1)))}
                        className="w-12 px-2 py-2 text-center border-x border-white/30 focus:outline-none bg-transparent text-[var(--text-primary)] text-sm font-semibold focus:ring-1 focus:ring-[var(--accent-electric)] focus:border-transparent"
                      />
                      <button
                        onClick={() => setQuantity(Math.min(currentProduct.stock, quantity + 1))}
                        className="p-2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10 transition-all duration-200 disabled:opacity-50"
                        disabled={quantity >= currentProduct.stock}
                      >
                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                        </svg>
                      </button>
                    </div>
                    <span className="text-[var(--text-secondary)] text-xs">
                      Total: <span className="font-semibold text-[var(--accent-electric)]">${((Number(currentPrice) || 0) * quantity).toFixed(2)}</span>
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Enhanced Action Buttons */}
            <div className="grid grid-cols-2 gap-3">
              <button
                onClick={(e) => handleAddToCart(currentProduct, quantity, e)}
                disabled={currentProduct.stock === 0 || !!isInCart(currentProduct.id)}
                className={`group relative overflow-hidden py-3 px-4 rounded-xl font-semibold text-sm transition-all duration-300 transform ${
                  !(currentProduct.stock > 0)
                    ? 'bg-gray-500/20 text-gray-400 cursor-not-allowed'
                    : isInCart(currentProduct.id)
                    ? 'bg-green-500/20 text-green-400 border border-green-500/40 shadow-lg shadow-green-500/10'
                    : 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white hover:scale-105 shadow-lg shadow-[var(--accent-electric)]/20'
                }`}
              >
                <div className="relative z-10 flex items-center justify-center space-x-1">
                  {currentProduct.stock === 0 ? (
                    <>
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728L5.636 5.636m12.728 12.728L18 12M6 6l12 12" />
                      </svg>
                      <span>Out of Stock</span>
                    </>
                  ) : isInCart(currentProduct.id) ? (
                    <>
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                      </svg>
                      <span>Added</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v6a2 2 0 01-2 2H9a2 2 0 01-2-2v-6m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
                      </svg>
                      <span>Add to Cart</span>
                    </>
                  )}
                </div>
              </button>
              
              <button
                onClick={(e) => handleWishlistToggle(currentProduct, e)}
                className={`group relative overflow-hidden py-3 px-4 border rounded-xl font-semibold text-sm transition-all duration-300 transform hover:scale-105 ${
                  isInWishlist(currentProduct.id)
                    ? 'border-pink-500/50 bg-pink-500/20 text-pink-400 shadow-lg shadow-pink-500/10'
                    : 'border-white/30 bg-white/5 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10 hover:border-white/50'
                } backdrop-blur-xl`}
              >
                <div className="relative z-10 flex items-center justify-center space-x-1">
                  <svg className="w-4 h-4" fill={isInWishlist(currentProduct.id) ? 'currentColor' : 'none'} stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                  </svg>
                  <span>{isInWishlist(currentProduct.id) ? 'Wishlist' : 'Wishlist'}</span>
                </div>
              </button>
            </div>
          </div>

          {/* Enhanced Shipping Info */}
          {(currentProduct as any).shippingInfo && (
            <div className="glass rounded-xl p-3 border border-white/20 backdrop-blur-xl">
              <div className="flex items-center space-x-2 mb-2">
                <div className="w-6 h-6 bg-gradient-to-br from-blue-500/20 to-cyan-500/20 rounded-lg flex items-center justify-center">
                  <svg className="w-3 h-3 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
                  </svg>
                </div>
                <h4 className="text-sm font-bold text-[var(--text-primary)]">Shipping</h4>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {(currentProduct as any).shippingInfo.freeShipping && (
                  <div className="flex items-center space-x-2 p-2 rounded-lg bg-green-500/10 border border-green-500/20">
                    <div className="w-5 h-5 bg-green-500/20 rounded flex items-center justify-center">
                      <svg className="w-3 h-3 text-green-400" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                      </svg>
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-green-400">Free Shipping</p>
                    </div>
                  </div>
                )}
                {(currentProduct as any).shippingInfo.estimatedDelivery && (
                  <div className="flex items-center space-x-2 p-2 rounded-lg bg-blue-500/10 border border-blue-500/20">
                    <div className="w-5 h-5 bg-blue-500/20 rounded flex items-center justify-center">
                      <svg className="w-3 h-3 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    </div>
                    <div>
                      <p className="text-xs font-semibold text-blue-400">{(currentProduct as any).shippingInfo.estimatedDelivery}</p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Enhanced Product Tags */}
          {currentProduct.tags && currentProduct.tags.length > 0 && (
            <div className="glass rounded-xl p-3 border border-white/20 backdrop-blur-xl">
              <div className="flex items-center space-x-2 mb-2">
                <div className="w-6 h-6 bg-gradient-to-br from-purple-500/20 to-pink-500/20 rounded-lg flex items-center justify-center">
                  <svg className="w-3 h-3 text-purple-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z" />
                  </svg>
                </div>
                <h4 className="text-sm font-bold text-[var(--text-primary)]">Tags</h4>
              </div>
              <div className="flex flex-wrap gap-2">
                {currentProduct.tags.map((tag, index) => (
                  <span
                    key={tag}
                    className={`group relative overflow-hidden px-2 py-1 rounded-lg text-xs font-semibold transition-all duration-300 hover:scale-105 cursor-pointer ${
                      index % 4 === 0 ? 'bg-gradient-to-r from-blue-500/20 to-cyan-500/20 text-blue-400 border border-blue-500/30' :
                      index % 4 === 1 ? 'bg-gradient-to-r from-purple-500/20 to-pink-500/20 text-purple-400 border border-purple-500/30' :
                      index % 4 === 2 ? 'bg-gradient-to-r from-green-500/20 to-emerald-500/20 text-green-400 border border-green-500/30' :
                      'bg-gradient-to-r from-orange-500/20 to-red-500/20 text-orange-400 border border-orange-500/30'
                    }`}
                  >
                    <span className="relative z-10">#{tag}</span>
                    <div className="absolute inset-0 bg-white/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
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