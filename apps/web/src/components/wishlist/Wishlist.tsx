import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { loadWishlist, removeFromWishlist, clearWishlist } from '../../store/slices/wishlistSlice';
import { addToCartHybrid } from '../../store/slices/cartSlice';
import { addToast } from '../../store/slices/uiSlice';
import type { WishlistItem } from '../../types';

const Wishlist: React.FC = () => {
  const dispatch = useAppDispatch();
  const { items, isLoading } = useAppSelector((state) => state.wishlist);
  const { items: cartItems } = useAppSelector((state) => state.cart);

  useEffect(() => {
    dispatch(loadWishlist());
  }, [dispatch]);

  const handleRemoveFromWishlist = (productId: string, productName: string) => {
    dispatch(removeFromWishlist(productId));
    dispatch(addToast({
      type: 'info',
      title: 'Removed from Wishlist',
      message: `${productName} has been removed from your wishlist.`,
    }));
  };

  const handleMoveToCart = (item: WishlistItem) => {
    dispatch(addToCartHybrid({ product: item.product, quantity: 1 }));
    dispatch(removeFromWishlist(item.product.id));
    dispatch(addToast({
      type: 'success',
      title: 'Moved to Cart',
      message: `${item.product.name} has been moved to your cart.`,
    }));
  };

  const handleClearWishlist = () => {
    dispatch(clearWishlist());
    dispatch(addToast({
      type: 'info',
      title: 'Wishlist Cleared',
      message: 'All items have been removed from your wishlist.',
    }));
  };

  const handleMoveAllToCart = () => {
    let movedCount = 0;
    items.forEach(item => {
      if (item.product.stock > 0 && !isInCart(item.product.id)) {
        dispatch(addToCartHybrid({ product: item.product, quantity: 1 }));
        movedCount++;
      }
    });
    
    if (movedCount > 0) {
      dispatch(clearWishlist());
      dispatch(addToast({
        type: 'success',
        title: 'Items Moved to Cart',
        message: `${movedCount} item${movedCount !== 1 ? 's' : ''} moved to your cart.`,
      }));
    } else {
      dispatch(addToast({
        type: 'warning',
        title: 'No Items Moved',
        message: 'No available items to move to cart.',
      }));
    }
  };

  const isInCart = (productId: string) => {
    return cartItems.some(item => item.product.id === productId);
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
            <p className="text-[var(--text-secondary)] font-medium animate-pulse">Loading your wishlist...</p>
          </div>
        </div>
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
        <div className="container mx-auto px-4 py-8">
          <div className="text-center py-16 space-y-8">
            <div className="relative mx-auto w-32 h-32">
              <div className="absolute inset-0 bg-gradient-to-br from-pink-500/20 to-red-500/20 rounded-3xl rotate-45"></div>
              <div className="absolute inset-4 bg-[var(--bg-card)] rounded-2xl flex items-center justify-center">
                <svg className="w-12 h-12 text-pink-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                </svg>
              </div>
            </div>
            <div className="space-y-4">
              <h3 className="text-3xl font-bold text-[var(--text-primary)]">Your wishlist is empty</h3>
              <p className="text-lg text-[var(--text-secondary)] max-w-md mx-auto leading-relaxed">
                Discover amazing products and save your favorites for later. Start building your dream collection!
              </p>
            </div>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <Link
                to="/products"
                className="btn-primary-gradient px-8 py-4 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 shadow-xl flex items-center space-x-3"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
                <span>Browse Products</span>
              </Link>
              <Link
                to="/cart"
                className="btn-secondary px-8 py-4 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 flex items-center space-x-3"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m2.6 8L6 13M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v4a2 2 0 01-2 2H9a2 2 0 01-2-2v-4m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
                </svg>
                <span>View Cart</span>
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      <div className="container mx-auto px-4 py-8">
        {/* Premium Header */}
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between mb-8 gap-6 animate-fade-in-up">
          <div className="space-y-3">
            <h1 className="text-4xl lg:text-5xl font-bold text-gradient flex items-center space-x-3">
              <div className="w-12 h-12 bg-gradient-to-br from-pink-500 to-red-500 rounded-2xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
                </svg>
              </div>
              <span>My Wishlist</span>
            </h1>
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-pink-500 rounded-full animate-pulse"></div>
              <p className="text-[var(--text-secondary)] text-lg font-medium">
                {items.length} item{items.length !== 1 ? 's' : ''} saved for later
              </p>
            </div>
          </div>
          
          <div className="flex flex-col sm:flex-row gap-3">
            <button
              onClick={handleMoveAllToCart}
              className="group btn-primary-gradient px-6 py-3 rounded-2xl font-bold hover:scale-105 transition-all duration-300 shadow-xl flex items-center justify-center space-x-2"
            >
              <svg className="w-5 h-5 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m2.6 8L6 13M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v4a2 2 0 01-2 2H9a2 2 0 01-2-2v-4m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
              </svg>
              <span>Move All to Cart</span>
            </button>
            <button
              onClick={handleClearWishlist}
              className="group glass px-6 py-3 rounded-2xl border border-red-500/30 text-red-400 hover:bg-red-500/10 font-bold hover:scale-105 transition-all duration-300 flex items-center justify-center space-x-2"
            >
              <svg className="w-5 h-5 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
              </svg>
              <span>Clear Wishlist</span>
            </button>
          </div>
        </div>

      {/* Wishlist Items */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {items.map((item) => (
          <div key={item.product.id} className="group relative bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
            <div className="relative">
              <Link to={`/products/${item.product.slug}`}>
                <img
                  src={item.product.images[0] || '/placeholder-product.jpg'}
                  alt={item.product.name}
                  className="w-full h-48 object-cover group-hover:scale-105 transition-transform duration-300"
                />
              </Link>
              
              {/* Badges */}
              <div className="absolute top-2 left-2 space-y-1">
                {item.product.onSale && (
                  <span className="bg-red-500 text-white text-xs px-2 py-1 rounded">
                    -{item.product.discount}%
                  </span>
                )}
                {(item.product as any).newArrival && (
                  <span className="bg-green-500 text-white text-xs px-2 py-1 rounded">
                    New
                  </span>
                )}
                {(item.product as any).bestSeller && (
                  <span className="bg-blue-500 text-white text-xs px-2 py-1 rounded">
                    Best Seller
                  </span>
                )}
              </div>

              {/* Remove Button */}
              <button
                onClick={() => handleRemoveFromWishlist(item.product.id, item.product.name)}
                className="absolute top-2 right-2 p-2 bg-white rounded-full shadow-md text-gray-400 hover:text-red-500 transition-colors"
              >
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </button>

              {/* Stock Badge */}
              {!(item.product.stock > 0) && (
                <div className="absolute inset-0 bg-black bg-opacity-50 flex items-center justify-center">
                  <span className="bg-red-500 text-white text-sm px-3 py-1 rounded">
                    Out of Stock
                  </span>
                </div>
              )}
            </div>

            <div className="p-4">
              <Link to={`/products/${item.product.slug}`}>
                <h3 className="font-semibold text-gray-800 mb-2 hover:text-blue-600 line-clamp-2">
                  {item.product.name}
                </h3>
              </Link>
              
              <p className="text-sm text-gray-600 mb-3 line-clamp-2">
                {item.product.description}
              </p>

              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center space-x-2">
                  {item.product.salePrice ? (
                    <>
                      <span className="text-lg font-bold text-red-600">
                        ${(Number(item.product.salePrice) || 0).toFixed(2)}
                      </span>
                      <span className="text-sm text-gray-500 line-through">
                        ${(Number(item.product.price) || 0).toFixed(2)}
                      </span>
                    </>
                  ) : (
                    <span className="text-lg font-bold text-gray-800">
                      ${(Number(item.product.price) || 0).toFixed(2)}
                    </span>
                  )}
                </div>
                
                <div className="flex items-center">
                  <div className="flex text-yellow-400">
                    {[...Array(5)].map((_, i) => (
                      <svg
                        key={i}
                        className={`w-4 h-4 ${i < Math.floor(Number(item.product.rating) || 0) ? 'text-yellow-400' : 'text-gray-300'}`}
                        fill="currentColor"
                        viewBox="0 0 20 20"
                      >
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                    ))}
                  </div>
                  <span className="text-sm text-gray-600 ml-1">
                    {(Number(item.product.rating) || 0).toFixed(1)}
                  </span>
                </div>
              </div>

              {/* Added Date */}
              <div className="text-xs text-gray-500 mb-3">
                Added {new Date(item.addedAt).toLocaleDateString()}
              </div>

              {/* Action Buttons */}
              <div className="space-y-2">
                <button
                  onClick={() => handleMoveToCart(item)}
                  disabled={!(item.product.stock > 0) || isInCart(item.product.id)}
                  className={`w-full py-2 px-4 rounded-md font-medium transition-colors ${
                    !(item.product.stock > 0)
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : isInCart(item.product.id)
                      ? 'bg-green-500 text-white'
                      : 'bg-blue-600 text-white hover:bg-blue-700'
                  }`}
                >
                  {!(item.product.stock > 0) 
                    ? 'Out of Stock' 
                    : isInCart(item.product.id) 
                    ? 'In Cart' 
                    : 'Move to Cart'
                  }
                </button>
                
                <button
                  onClick={() => handleRemoveFromWishlist(item.product.id, item.product.name)}
                  className="w-full py-2 px-4 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 transition-colors text-sm"
                >
                  Remove from Wishlist
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

        {/* Premium Quick Stats */}
        <div className="mt-16 glass rounded-3xl p-8 border border-white/10 backdrop-blur-xl animate-fade-in-up">
          <h3 className="text-2xl font-bold text-[var(--text-primary)] mb-8 flex items-center space-x-3">
            <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-xl flex items-center justify-center">
              <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            </div>
            <span>Wishlist Summary</span>
          </h3>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="glass rounded-2xl p-6 border border-white/10 text-center hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105">
              <div className="w-12 h-12 bg-gradient-to-br from-blue-500/20 to-[var(--accent-electric)]/20 rounded-2xl mx-auto mb-4 flex items-center justify-center">
                <svg className="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                </svg>
              </div>
              <div className="text-3xl font-bold text-gradient mb-2">{items.length}</div>
              <div className="text-sm text-[var(--text-secondary)] font-medium">Total Items</div>
            </div>
            <div className="glass rounded-2xl p-6 border border-white/10 text-center hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105">
              <div className="w-12 h-12 bg-gradient-to-br from-green-500/20 to-emerald-500/20 rounded-2xl mx-auto mb-4 flex items-center justify-center">
                <svg className="w-6 h-6 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <div className="text-3xl font-bold text-green-400 mb-2">
                {items.filter(item => item.product.stock > 0).length}
              </div>
              <div className="text-sm text-[var(--text-secondary)] font-medium">Available</div>
            </div>
            <div className="glass rounded-2xl p-6 border border-white/10 text-center hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105">
              <div className="w-12 h-12 bg-gradient-to-br from-red-500/20 to-pink-500/20 rounded-2xl mx-auto mb-4 flex items-center justify-center">
                <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v13m0-13V6a2 2 0 112 2h-2zm0 0V5.5A2.5 2.5 0 109.5 8H12zm-7 4h14M5 12a2 2 0 110-4h14a2 2 0 110 4M5 12v7a2 2 0 002 2h10a2 2 0 002-2v-7" />
                </svg>
              </div>
              <div className="text-3xl font-bold text-red-400 mb-2">
                {items.filter(item => item.product.onSale).length}
              </div>
              <div className="text-sm text-[var(--text-secondary)] font-medium">On Sale</div>
            </div>
            <div className="glass rounded-2xl p-6 border border-white/10 text-center hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105">
              <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-2xl mx-auto mb-4 flex items-center justify-center">
                <svg className="w-6 h-6 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                </svg>
              </div>
              <div className="text-3xl font-bold text-gradient mb-2">
                ${items.reduce((total, item) => {
                  const price = Number(item.product.salePrice) || Number(item.product.price) || 0;
                  return total + price;
                }, 0).toFixed(2)}
              </div>
              <div className="text-sm text-[var(--text-secondary)] font-medium">Total Value</div>
            </div>
          </div>
        </div>

        {/* Premium Continue Shopping */}
        <div className="mt-12 text-center animate-fade-in-up">
          <Link
            to="/products"
            className="group inline-flex items-center space-x-3 glass px-8 py-4 rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105 font-semibold text-lg"
          >
            <svg className="w-6 h-6 group-hover:-translate-x-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16l-4-4m0 0l4-4m-4 4h18" />
            </svg>
            <span>Continue Shopping</span>
          </Link>
        </div>
      </div>
    </div>
  );
};

export default Wishlist;