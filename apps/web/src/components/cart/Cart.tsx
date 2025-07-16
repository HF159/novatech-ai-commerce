import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../../store';
import { loadCartSafe, removeFromCart, updateCartItemQuantity, clearCart } from '../../store/slices/cartSlice';
import { addToWishlist } from '../../store/slices/wishlistSlice';
import { addToast } from '../../store/slices/uiSlice';
import { orderService } from '../../services/orderService';
import { api } from '../../services/api';
import { couponService, type Coupon } from '../../services/couponService';
import type { CartItem } from '../../types';
import { Button, Card, LoadingSpinner } from '../shared';

interface CheckoutFormData {
  name: string;
  phone: string;
  address: string;
  city: string;
  notes?: string;
}

const Cart: React.FC = () => {
  const dispatch = useAppDispatch();
  const { items, total, itemCount, isLoading } = useAppSelector((state) => state.cart);
  const { isAuthenticated, user, token } = useAppSelector((state) => state.auth);
  
  // Checkout state
  const [showCheckoutModal, setShowCheckoutModal] = useState(false);
  const [isSubmittingOrder, setIsSubmittingOrder] = useState(false);
  const [checkoutFormData, setCheckoutFormData] = useState<CheckoutFormData>({
    name: '',
    phone: '',
    address: '',
    city: '',
    notes: '',
  });

  const [hasLoadedOnce, setHasLoadedOnce] = useState(false);
  
  // Coupon state
  const [couponCode, setCouponCode] = useState('');
  const [appliedCoupon, setAppliedCoupon] = useState<Coupon | null>(null);
  const [couponDiscount, setCouponDiscount] = useState(0);
  const [isValidatingCoupon, setIsValidatingCoupon] = useState(false);
  const [couponError, setCouponError] = useState('');

  useEffect(() => {
    if (!hasLoadedOnce && items.length === 0) {
      dispatch(loadCartSafe());
      setHasLoadedOnce(true);
    }
  }, [dispatch, hasLoadedOnce, items.length]);

  const handleQuantityChange = (productId: string, quantity: number) => {
    if (quantity < 1) {
      handleRemoveItem(productId);
      return;
    }
    dispatch(updateCartItemQuantity({ productId, quantity }));
  };

  const handleRemoveItem = (productId: string) => {
    dispatch(removeFromCart(productId));
    dispatch(addToast({
      type: 'info',
      title: 'Item Removed',
      message: 'Item has been removed from your cart.',
    }));
  };

  const handleMoveToWishlist = (item: CartItem) => {
    dispatch(addToWishlist(item.product));
    dispatch(removeFromCart(item.product.id));
    dispatch(addToast({
      type: 'success',
      title: 'Moved to Wishlist',
      message: `${item.product.name} has been moved to your wishlist.`,
    }));
  };

  const handleClearCart = () => {
    dispatch(clearCart());
    dispatch(addToast({
      type: 'info',
      title: 'Cart Cleared',
      message: 'All items have been removed from your cart.',
    }));
  };

  const handleCheckout = () => {
    setShowCheckoutModal(true);
    // Pre-fill form with user info if available
    if (user) {
      setCheckoutFormData(prev => ({
        ...prev,
        name: `${user.firstName} ${user.lastName}`.trim() || '',
      }));
    }
  };

  const handleCloseCheckoutModal = () => {
    setShowCheckoutModal(false);
    setCheckoutFormData({
      name: '',
      phone: '',
      address: '',
      city: '',
      notes: '',
    });
  };

  const handleSubmitOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!user) {
      dispatch(addToast({
        type: 'error',
        title: 'Authentication Required',
        message: 'Please log in to complete your order.',
      }));
      return;
    }

    if (items.length === 0) {
      dispatch(addToast({
        type: 'error',
        title: 'Empty Cart',
        message: 'Your cart is empty. Please add some items before placing an order.',
      }));
      return;
    }

    setIsSubmittingOrder(true);
    
    try {
      // First, sync cart items with the backend so the order can be created
      const cartSyncData = {
        items: items.map(item => ({
          product: {
            id: item.product.id,
          },
          quantity: item.quantity,
        }))
      };
      
      try {
        await api.post('/cart/sync', cartSyncData);
      } catch (syncError) {
        // Continue with order creation even if sync fails
      }
      
      // Now create the order using the correct format expected by Laravel API
      const orderData = {
        shipping_address: {
          name: checkoutFormData.name,
          address_line_1: checkoutFormData.address,
          city: checkoutFormData.city,
          state: 'N/A',
          postal_code: '00000',
          country: 'Palestine',
          phone: checkoutFormData.phone || '',
        },
        payment_method: 'cash_on_delivery',
        notes: checkoutFormData.notes || '',
        coupon_code: appliedCoupon?.code || null,
        coupon_discount: couponDiscount || 0,
        subtotal: Number(total) || 0,
        final_total: finalTotal || 0,
      };

      const response = await api.post('/orders', orderData);
      const order = response.data.order || response.data;
      
      // Clear cart after successful order
      dispatch(clearCart());
      
      // Show success message
      dispatch(addToast({
        type: 'success',
        title: 'Order Placed Successfully!',
        message: `Your order #${order.order_number || order.id} has been placed and will be delivered soon.`,
      }));
      
      // Close modal
      handleCloseCheckoutModal();
      
    } catch (error: any) {
      
      let errorMessage = 'Failed to place order. Please try again.';
      let errorTitle = 'Order Failed';
      
      if (error.code === 'ECONNREFUSED' || error.message?.includes('Network Error')) {
        errorTitle = 'Backend Not Available';
        errorMessage = 'The Laravel backend server is not running on port 8000. Please start the backend server first.';
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.response?.data?.errors) {
        errorTitle = 'Validation Failed';
        const errors = Object.values(error.response.data.errors).flat();
        errorMessage = errors.join(', ');
      } else if (error.response?.status === 422) {
        errorTitle = 'Validation Failed';
        errorMessage = 'Please check all required fields are filled correctly.';
      } else if (error.response?.status === 500) {
        errorTitle = 'Server Error';
        errorMessage = 'Internal server error. Please check the Laravel backend logs.';
      }
      
      dispatch(addToast({
        type: 'error',
        title: errorTitle,
        message: errorMessage,
      }));
    } finally {
      setIsSubmittingOrder(false);
    }
  };

  // Coupon handlers
  const handleApplyCoupon = async () => {
    if (!couponCode.trim()) {
      setCouponError('Please enter a coupon code');
      return;
    }

    setIsValidatingCoupon(true);
    setCouponError('');

    try {
      const validation = await couponService.validateCoupon(couponCode.trim(), Number(total));
      
      if (validation.valid && validation.coupon) {
        setAppliedCoupon(validation.coupon);
        setCouponDiscount(validation.discount_amount || 0);
        dispatch(addToast({
          type: 'success',
          title: 'Coupon Applied!',
          message: `${validation.coupon.code} applied successfully. You saved $${(validation.discount_amount || 0).toFixed(2)}!`,
        }));
      } else {
        setCouponError(validation.message || 'Invalid coupon code');
      }
    } catch (error: any) {
      setCouponError(error.message || 'Failed to validate coupon');
    } finally {
      setIsValidatingCoupon(false);
    }
  };

  const handleRemoveCoupon = () => {
    setAppliedCoupon(null);
    setCouponDiscount(0);
    setCouponCode('');
    setCouponError('');
    dispatch(addToast({
      type: 'info',
      title: 'Coupon Removed',
      message: 'Coupon has been removed from your order.',
    }));
  };

  const calculateItemTotal = (item: CartItem) => {
    const price = Number(item.product.salePrice) || Number(item.product.price) || 0;
    return price * item.quantity;
  };

  // Pricing calculations with coupon
  const subtotal = Number(total) || 0;
  const discountedSubtotal = Math.max(0, subtotal - couponDiscount);
  const shippingCost = discountedSubtotal > 50 ? 0 : 9.99;
  const tax = discountedSubtotal * 0.08; // 8% tax on discounted amount
  const finalTotal = discountedSubtotal + shippingCost + tax;

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
        <div className="container mx-auto px-4 py-8">
          <div className="flex items-center justify-center h-64">
            <LoadingSpinner size="xl" text="Loading your cart..." />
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
              <div className="absolute inset-0 bg-gradient-to-br from-[var(--accent-electric)]/20 to-[var(--accent-purple)]/20 rounded-3xl rotate-45"></div>
              <div className="absolute inset-4 bg-[var(--bg-card)] rounded-2xl flex items-center justify-center">
                <svg className="w-12 h-12 text-[var(--text-secondary)]" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 3h2l.4 2M7 13h10l4-8H5.4m2.6 8L6 13M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17M17 13v4a2 2 0 01-2 2H9a2 2 0 01-2-2v-4m8 0V9a2 2 0 00-2-2H9a2 2 0 00-2 2v4.01" />
                </svg>
              </div>
            </div>
            <div className="space-y-4">
              <h3 className="text-3xl font-bold text-[var(--text-primary)]">Your cart is empty</h3>
              <p className="text-lg text-[var(--text-secondary)] max-w-md mx-auto leading-relaxed">
                Discover our premium collection and add items to your cart to get started.
              </p>
            </div>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <Link
                to="/products"
                className="btn-primary-gradient px-8 py-4 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 shadow-xl flex items-center space-x-3"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l-1 12H6L5 9z" />
                </svg>
                <span>Start Shopping</span>
              </Link>
              <Link
                to="/wishlist"
                className="btn-secondary px-8 py-4 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 flex items-center space-x-3"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                </svg>
                <span>View Wishlist</span>
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <>
    <div className="min-h-screen bg-gradient-to-br from-[var(--bg-primary)] via-[var(--bg-secondary)] to-[var(--bg-tertiary)]">
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between mb-8 gap-4 animate-fade-in-up">
          <div className="space-y-2">
            <h1 className="text-4xl lg:text-5xl font-bold text-gradient">Shopping Cart</h1>
            <p className="text-[var(--text-secondary)] text-lg font-medium">
              Review your items and proceed to checkout
            </p>
          </div>
          <div className="glass px-6 py-3 rounded-2xl border border-white/20">
            <div className="flex items-center space-x-3">
              <div className="w-3 h-3 bg-[var(--accent-electric)] rounded-full animate-pulse"></div>
              <span className="text-[var(--text-primary)] font-bold text-lg">
                {itemCount} item{itemCount !== 1 ? 's' : ''}
              </span>
            </div>
          </div>
        </div>

        <div className="grid lg:grid-cols-3 gap-8">
          {/* Premium Cart Items */}
          <div className="lg:col-span-2 space-y-6">
            <div className="glass rounded-3xl border border-white/10 backdrop-blur-xl animate-fade-in-left">
              <div className="p-8">
                <div className="flex items-center justify-between mb-8">
                  <h2 className="text-2xl font-bold text-[var(--text-primary)] flex items-center space-x-3">
                    <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
                      <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l-1 12H6L5 9z" />
                      </svg>
                    </div>
                    <span>Cart Items</span>
                  </h2>
                  <button
                    onClick={handleClearCart}
                    className="group flex items-center space-x-2 glass px-4 py-2 rounded-xl border border-red-500/30 text-red-400 hover:text-red-300 hover:bg-red-500/10 transition-all duration-300 hover:scale-105"
                  >
                    <svg className="w-4 h-4 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                    <span className="font-medium">Clear Cart</span>
                  </button>
                </div>

                <div className="space-y-6">
                  {items.map((item, index) => (
                    <div key={item.product.id} className="group glass rounded-2xl p-6 border border-white/10 hover:border-[var(--accent-electric)]/30 transition-all duration-300 animate-fade-in-up" style={{animationDelay: `${index * 0.1}s`}}>
                      <div className="flex items-start space-x-6">
                        <Link to={`/products/${item.product.slug}`} className="group/image flex-shrink-0">
                          <div className="relative overflow-hidden rounded-2xl">
                            <img
                              src={item.product.images && item.product.images.length > 0 ? item.product.images[0] : '/placeholder-product.jpg'}
                              alt={item.product.name}
                              className="w-24 h-24 object-cover group-hover/image:scale-110 transition-transform duration-500"
                            />
                            <div className="absolute inset-0 bg-gradient-to-t from-black/20 via-transparent to-transparent opacity-0 group-hover/image:opacity-100 transition-opacity duration-300"></div>
                          </div>
                        </Link>

                        <div className="flex-1 min-w-0 space-y-4">
                          <div>
                            <Link
                              to={`/products/${item.product.slug}`}
                              className="text-xl font-bold text-[var(--text-primary)] hover:text-[var(--accent-electric)] transition-colors duration-300 line-clamp-2 leading-tight"
                            >
                              {item.product.name}
                            </Link>
                            <p className="text-[var(--text-secondary)] mt-2 line-clamp-2 leading-relaxed">
                              {item.product.description}
                            </p>
                          </div>
                          
                          <div className="flex items-center justify-between">
                            <div className="flex items-baseline space-x-3">
                              {item.product.salePrice ? (
                                <>
                                  <span className="text-2xl font-bold text-gradient">
                                    ${(Number(item.product.salePrice) || 0).toFixed(2)}
                                  </span>
                                  <span className="text-sm text-[var(--text-secondary)] line-through">
                                    ${(Number(item.product.price) || 0).toFixed(2)}
                                  </span>
                                </>
                              ) : (
                                <span className="text-2xl font-bold text-[var(--text-primary)]">
                                  ${(Number(item.product.price) || 0).toFixed(2)}
                                </span>
                              )}
                            </div>

                            <div className="flex items-center space-x-2">
                              <div className={`w-2 h-2 rounded-full ${item.product.stock > 0 ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
                              <span className={`text-sm font-medium ${
                                item.product.stock > 0 ? 'text-green-400' : 'text-red-400'
                              }`}>
                                {item.product.stock > 0 ? 'In Stock' : 'Out of Stock'}
                              </span>
                            </div>
                          </div>
                        </div>

                        <div className="flex flex-col items-end space-y-4">
                          {/* Premium Quantity Controls */}
                          <div className="flex items-center glass rounded-2xl border border-white/20 overflow-hidden">
                            <button
                              onClick={() => handleQuantityChange(item.product.id, item.quantity - 1)}
                              className="px-4 py-3 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/10 transition-all duration-300 disabled:opacity-50"
                              disabled={item.quantity <= 1}
                            >
                              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" />
                              </svg>
                            </button>
                            <span className="px-6 py-3 text-center border-x border-white/20 text-[var(--text-primary)] font-bold text-lg min-w-[4rem]">
                              {item.quantity}
                            </span>
                            <button
                              onClick={() => handleQuantityChange(item.product.id, item.quantity + 1)}
                              className="px-4 py-3 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:bg-white/10 transition-all duration-300 disabled:opacity-50"
                              disabled={item.quantity >= item.product.stock}
                            >
                              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
                              </svg>
                            </button>
                          </div>

                          {/* Premium Item Total */}
                          <div className="text-right">
                            <div className="text-sm text-[var(--text-secondary)] mb-1">Item Total</div>
                            <div className="text-2xl font-bold text-gradient">
                              ${(Number(calculateItemTotal(item)) || 0).toFixed(2)}
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Premium Action Buttons */}
                      <div className="flex items-center justify-end space-x-3 mt-6 pt-6 border-t border-white/10">
                        <button
                          onClick={() => handleMoveToWishlist(item)}
                          className="group flex items-center space-x-2 glass px-4 py-2 rounded-xl border border-[var(--accent-electric)]/30 text-[var(--accent-electric)] hover:bg-[var(--accent-electric)]/10 transition-all duration-300 hover:scale-105"
                        >
                          <svg className="w-4 h-4 group-hover:scale-110 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
                          </svg>
                          <span className="font-medium">Move to Wishlist</span>
                        </button>
                        <button
                          onClick={() => handleRemoveItem(item.product.id)}
                          className="group flex items-center space-x-2 glass px-4 py-2 rounded-xl border border-red-500/30 text-red-400 hover:bg-red-500/10 transition-all duration-300 hover:scale-105"
                        >
                          <svg className="w-4 h-4 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                          <span className="font-medium">Remove</span>
                        </button>
                      </div>
                    </div>
                  ))}                </div>
              </div>
            </div>

            {/* Premium Continue Shopping */}
            <div className="text-center animate-fade-in-up">
              <Link
                to="/products"
                className="group inline-flex items-center space-x-3 glass px-6 py-3 rounded-2xl border border-white/20 text-[var(--text-secondary)] hover:text-[var(--accent-electric)] hover:border-[var(--accent-electric)]/30 transition-all duration-300 hover:scale-105 font-semibold"
              >
                <svg className="w-5 h-5 group-hover:-translate-x-1 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16l-4-4m0 0l4-4m-4 4h18" />
                </svg>
                <span>Continue Shopping</span>
              </Link>
            </div>
          </div>

          {/* Premium Order Summary */}
          <div className="lg:col-span-1">
            <div className="glass rounded-3xl border border-white/10 p-8 sticky top-4 backdrop-blur-xl animate-fade-in-right">
              <h2 className="text-2xl font-bold text-[var(--text-primary)] mb-8 flex items-center space-x-3">
                <div className="w-8 h-8 bg-gradient-to-br from-green-500/20 to-[var(--accent-electric)]/20 rounded-xl flex items-center justify-center">
                  <svg className="w-4 h-4 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                  </svg>
                </div>
                <span>Order Summary</span>
              </h2>

              <div className="space-y-6">
                <div className="space-y-4">
                  <div className="flex justify-between items-center py-3">
                    <span className="text-[var(--text-secondary)] font-medium">Subtotal ({itemCount} items)</span>
                    <span className="font-bold text-[var(--text-primary)] text-lg">${(Number(total) || 0).toFixed(2)}</span>
                  </div>

                  {appliedCoupon && couponDiscount > 0 && (
                    <div className="flex justify-between items-center py-3">
                      <span className="text-green-400 font-medium flex items-center space-x-2">
                        <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" clipRule="evenodd" />
                        </svg>
                        <span>Coupon ({appliedCoupon.code})</span>
                      </span>
                      <span className="font-bold text-green-400 text-lg">-${couponDiscount.toFixed(2)}</span>
                    </div>
                  )}

                  <div className="flex justify-between items-center py-3">
                    <span className="text-[var(--text-secondary)] font-medium">Shipping</span>
                    <span className="font-bold text-lg">
                      {shippingCost === 0 ? (
                        <span className="text-green-400 flex items-center space-x-1">
                          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                          </svg>
                          <span>Free</span>
                        </span>
                      ) : (
                        <span className="text-[var(--text-primary)]">${(Number(shippingCost) || 0).toFixed(2)}</span>
                      )}
                    </span>
                  </div>

                  {shippingCost > 0 && (
                    <div className="glass rounded-xl p-4 border border-green-500/30">
                      <div className="flex items-center space-x-2 text-green-400">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        <span className="text-sm font-medium">
                          Add ${(Number(50 - total) || 0).toFixed(2)} more for free shipping
                        </span>
                      </div>
                    </div>
                  )}

                  <div className="flex justify-between items-center py-3">
                    <span className="text-[var(--text-secondary)] font-medium">Tax (8%)</span>
                    <span className="font-bold text-[var(--text-primary)] text-lg">${(Number(tax) || 0).toFixed(2)}</span>
                  </div>
                </div>

                {/* Coupon Section */}
                <div className="glass rounded-2xl p-6 border border-white/10 space-y-4">
                  <h4 className="text-lg font-semibold text-[var(--text-primary)] flex items-center space-x-2">
                    <svg className="w-5 h-5 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
                    </svg>
                    <span>Have a Coupon?</span>
                  </h4>
                  
                  {!appliedCoupon ? (
                    <div className="space-y-3">
                      <div className="flex space-x-3">
                        <input
                          type="text"
                          value={couponCode}
                          onChange={(e) => setCouponCode(e.target.value.toUpperCase())}
                          onKeyPress={(e) => e.key === 'Enter' && handleApplyCoupon()}
                          placeholder="Enter coupon code"
                          className="input-modern flex-1"
                          disabled={isValidatingCoupon}
                        />
                        <button
                          onClick={handleApplyCoupon}
                          disabled={isValidatingCoupon || !couponCode.trim()}
                          className="btn-primary-gradient px-6 py-3 rounded-xl font-semibold disabled:opacity-50 disabled:cursor-not-allowed hover:scale-105 transition-all duration-300"
                        >
                          {isValidatingCoupon ? (
                            <div className="flex items-center space-x-2">
                              <div className="w-4 h-4 border-2 border-white/20 rounded-full animate-spin border-t-white"></div>
                              <span>Applying...</span>
                            </div>
                          ) : (
                            'Apply'
                          )}
                        </button>
                      </div>
                      {couponError && (
                        <p className="text-red-400 text-sm flex items-center space-x-1">
                          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                          </svg>
                          <span>{couponError}</span>
                        </p>
                      )}
                    </div>
                  ) : (
                    <div className="bg-green-500/20 border border-green-500/30 rounded-xl p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <div className="w-8 h-8 bg-green-500/30 rounded-lg flex items-center justify-center">
                            <svg className="w-4 h-4 text-green-400" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                            </svg>
                          </div>
                          <div>
                            <p className="font-semibold text-green-400">{appliedCoupon.code}</p>
                            <p className="text-sm text-green-300">
                              {appliedCoupon.type === 'percentage' ? `${appliedCoupon.value}% off` : `$${appliedCoupon.value} off`}
                            </p>
                          </div>
                        </div>
                        <div className="flex items-center space-x-3">
                          <span className="text-green-400 font-bold">-${couponDiscount.toFixed(2)}</span>
                          <button
                            onClick={handleRemoveCoupon}
                            className="text-green-300 hover:text-red-400 transition-colors p-1"
                            title="Remove coupon"
                          >
                            <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                              <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                            </svg>
                          </button>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                <div className="border-t border-white/20 pt-6">
                  <div className="flex justify-between items-center">
                    <span className="text-xl font-bold text-[var(--text-primary)]">Total</span>
                    <span className="text-3xl font-bold text-gradient">${(Number(finalTotal) || 0).toFixed(2)}</span>
                  </div>
                </div>
              </div>

              <div className="mt-8 space-y-4">
                {isAuthenticated ? (
                  <button 
                    onClick={handleCheckout}
                    className="group w-full btn-primary-gradient py-4 px-6 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 shadow-xl flex items-center justify-center space-x-3"
                  >
                    <svg className="w-5 h-5 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                    </svg>
                    <span>Proceed to Checkout</span>
                  </button>
                ) : (
                  <Link
                    to="/login"
                    className="group w-full btn-primary-gradient py-4 px-6 rounded-2xl font-bold text-lg hover:scale-105 transition-all duration-300 shadow-xl text-center flex items-center justify-center space-x-3"
                  >
                    <svg className="w-5 h-5 group-hover:rotate-12 transition-transform duration-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                    </svg>
                    <span>Sign In to Checkout</span>
                  </Link>
                )}
              </div>

              {/* Cash on Delivery Information */}
              <div className="mt-8 pt-6 border-t border-white/20">
                <div className="text-[var(--text-secondary)] font-medium mb-4 flex items-center space-x-2">
                  <svg className="w-4 h-4 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                  </svg>
                  <span>Payment Method:</span>
                </div>
                <div className="glass rounded-xl p-4 border border-green-500/30">
                  <div className="flex items-center space-x-3">
                    <div className="w-12 h-12 bg-gradient-to-br from-green-500/20 to-green-600/20 rounded-xl flex items-center justify-center">
                      <svg className="w-6 h-6 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                      </svg>
                    </div>
                    <div>
                      <h3 className="font-bold text-[var(--text-primary)] text-lg">Cash on Delivery</h3>
                      <p className="text-[var(--text-secondary)] text-sm">Pay when you receive your order</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* COD Benefits */}
              <div className="mt-6 text-center">
                <div className="glass rounded-xl p-4 border border-blue-500/30">
                  <div className="flex items-center justify-center space-x-2 text-blue-400">
                    <div className="w-6 h-6 bg-blue-500/20 rounded-full flex items-center justify-center">
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                      </svg>
                    </div>
                    <span className="font-semibold">Safe & Convenient</span>
                  </div>
                  <p className="text-[var(--text-secondary)] text-sm mt-2">
                    Inspect your order before payment - Risk-free shopping
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    {/* Checkout Modal */}
    {showCheckoutModal && (
      <div className="fixed inset-0 bg-black/80 flex items-center justify-center p-4 z-50">
        <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-2xl p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto backdrop-blur-xl">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-[var(--text-primary)] flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-xl flex items-center justify-center">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
              <span>Complete Your Order</span>
            </h2>
            <button
              onClick={handleCloseCheckoutModal}
              className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <form onSubmit={handleSubmitOrder} className="space-y-6">
            {/* Order Summary */}
            <div className="glass rounded-xl p-6 border border-white/10">
              <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-4">Order Summary</h3>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-[var(--text-secondary)]">Subtotal ({itemCount} items)</span>
                  <span className="text-[var(--text-primary)] font-semibold">${total.toFixed(2)}</span>
                </div>
                
                {appliedCoupon && couponDiscount > 0 && (
                  <div className="flex justify-between">
                    <span className="text-green-400 font-medium flex items-center space-x-1">
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" clipRule="evenodd" />
                      </svg>
                      <span>Coupon ({appliedCoupon.code})</span>
                    </span>
                    <span className="text-green-400 font-semibold">-${couponDiscount.toFixed(2)}</span>
                  </div>
                )}
                
                <div className="flex justify-between">
                  <span className="text-[var(--text-secondary)]">Shipping</span>
                  <span className="text-[var(--text-primary)] font-semibold">
                    {shippingCost === 0 ? 'Free' : `$${shippingCost.toFixed(2)}`}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-[var(--text-secondary)]">Tax</span>
                  <span className="text-[var(--text-primary)] font-semibold">${tax.toFixed(2)}</span>
                </div>
                <div className="border-t border-white/10 pt-3">
                  <div className="flex justify-between">
                    <span className="text-xl font-bold text-[var(--text-primary)]">Total</span>
                    <span className="text-xl font-bold text-[var(--accent-electric)]">${finalTotal.toFixed(2)}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Delivery Information */}
            <div className="glass rounded-xl p-6 border border-white/10">
              <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-4">Delivery Information</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    Full Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={checkoutFormData.name}
                    onChange={(e) => setCheckoutFormData(prev => ({ ...prev, name: e.target.value }))}
                    className="input-modern w-full"
                    placeholder="Enter your full name"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    Phone Number *
                  </label>
                  <input
                    type="tel"
                    required
                    value={checkoutFormData.phone}
                    onChange={(e) => setCheckoutFormData(prev => ({ ...prev, phone: e.target.value }))}
                    className="input-modern w-full"
                    placeholder="Enter your phone number"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    Address *
                  </label>
                  <input
                    type="text"
                    required
                    value={checkoutFormData.address}
                    onChange={(e) => setCheckoutFormData(prev => ({ ...prev, address: e.target.value }))}
                    className="input-modern w-full"
                    placeholder="Enter your delivery address"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    City *
                  </label>
                  <input
                    type="text"
                    required
                    value={checkoutFormData.city}
                    onChange={(e) => setCheckoutFormData(prev => ({ ...prev, city: e.target.value }))}
                    className="input-modern w-full"
                    placeholder="Enter your city"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-[var(--text-secondary)] mb-2">
                    Order Notes (Optional)
                  </label>
                  <textarea
                    rows={3}
                    value={checkoutFormData.notes}
                    onChange={(e) => setCheckoutFormData(prev => ({ ...prev, notes: e.target.value }))}
                    className="input-modern w-full resize-none"
                    placeholder="Any special instructions for your order..."
                  />
                </div>
              </div>
            </div>

            {/* Payment Method */}
            <div className="glass rounded-xl p-6 border border-white/10">
              <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-4">Payment Method</h3>
              <div className="glass rounded-xl p-4 border border-green-500/30">
                <div className="flex items-center space-x-3">
                  <div className="w-12 h-12 bg-gradient-to-br from-green-500/20 to-green-600/20 rounded-xl flex items-center justify-center">
                    <svg className="w-6 h-6 text-green-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                    </svg>
                  </div>
                  <div>
                    <h4 className="font-semibold text-[var(--text-primary)]">Cash on Delivery</h4>
                    <p className="text-sm text-[var(--text-secondary)]">Pay when you receive your order</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Form Actions */}
            <div className="flex items-center justify-end space-x-4 pt-6 border-t border-white/10">
              <button
                type="button"
                onClick={handleCloseCheckoutModal}
                className="btn-secondary px-6 py-2"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isSubmittingOrder}
                className="btn-primary px-6 py-2 flex items-center space-x-2"
              >
                {isSubmittingOrder ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white/20 rounded-full animate-spin border-t-white"></div>
                    <span>Placing Order...</span>
                  </>
                ) : (
                  <>
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                    <span>Place Order</span>
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    )}
    </>
  );
};

export default Cart;