import React, { useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store';
import { addToast } from '../../store/slices/uiSlice';
import { clearCart } from '../../store/slices/cartSlice';
import { orderService } from '../../services/orderService';
import { useNavigate } from 'react-router-dom';

interface ShippingAddress {
  firstName: string;
  lastName: string;
  email: string;
  phone: string;
  address: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
}

interface CheckoutFormProps {
  onClose: () => void;
}

const CheckoutForm: React.FC<CheckoutFormProps> = ({ onClose }) => {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { items, total } = useAppSelector((state) => state.cart);
  const { user, isAuthenticated } = useAppSelector((state) => state.auth);
  
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [shippingAddress, setShippingAddress] = useState<ShippingAddress>({
    firstName: (user as any)?.name?.split(' ')[0] || '',
    lastName: (user as any)?.name?.split(' ').slice(1).join(' ') || '',
    email: user?.email || '',
    phone: '',
    address: '',
    city: '',
    state: '',
    zipCode: '',
    country: 'United States'
  });

  const [errors, setErrors] = useState<Partial<ShippingAddress>>({});

  const validateForm = (): boolean => {
    const newErrors: Partial<ShippingAddress> = {};

    if (!shippingAddress.firstName.trim()) {
      newErrors.firstName = 'First name is required';
    }
    if (!shippingAddress.lastName.trim()) {
      newErrors.lastName = 'Last name is required';
    }
    if (!shippingAddress.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(shippingAddress.email)) {
      newErrors.email = 'Please enter a valid email address';
    }
    if (!shippingAddress.phone.trim()) {
      newErrors.phone = 'Phone number is required';
    } else if (!/^\+?[\d\s\-\(\)]{10,}$/.test(shippingAddress.phone)) {
      newErrors.phone = 'Please enter a valid phone number';
    }
    if (!shippingAddress.address.trim()) {
      newErrors.address = 'Address is required';
    }
    if (!shippingAddress.city.trim()) {
      newErrors.city = 'City is required';
    }
    if (!shippingAddress.state.trim()) {
      newErrors.state = 'State is required';
    }
    if (!shippingAddress.zipCode.trim()) {
      newErrors.zipCode = 'ZIP code is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleInputChange = (field: keyof ShippingAddress, value: string) => {
    setShippingAddress(prev => ({ ...prev, [field]: value }));
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: undefined }));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) {
      dispatch(addToast({
        type: 'error',
        title: 'Validation Error',
        message: 'Please fill in all required fields correctly'
      }));
      return;
    }

    setIsSubmitting(true);
    try {
      // Calculate order totals
      const subtotal = items.reduce((sum, item) => {
        const price = Number(item.product.salePrice) || Number(item.product.price) || 0;
        return sum + (price * item.quantity);
      }, 0);
      
      const shippingCost = subtotal >= 50 ? 0 : 9.99;
      const tax = subtotal * 0.08; // 8% tax
      const totalAmount = subtotal + shippingCost + tax;

      // Prepare order data
      const orderData = {
        items: items.map(item => ({
          product_id: item.product.id,
          quantity: item.quantity,
          price: Number(item.product.salePrice) || Number(item.product.price) || 0,
          product_name: item.product.name,
          product_image: item.product.images?.[0] || ''
        })),
        shipping_address: shippingAddress,
        billing_address: shippingAddress, // Same as shipping for now
        payment_method: 'cash_on_delivery',
        subtotal,
        shipping_cost: shippingCost,
        tax,
        total: totalAmount,
        notes: `Order placed ${isAuthenticated ? 'by authenticated user' : 'as guest'}`
      };

      // Create order
      const createdOrder = await orderService.createOrder(orderData);

      // Clear cart after successful order
      dispatch(clearCart());

      // Show success message
      dispatch(addToast({
        type: 'success',
        title: 'Order Placed Successfully!',
        message: `Your order #${createdOrder.id} has been placed. You will receive a confirmation email shortly.`
      }));

      // Close modal and redirect
      onClose();
      navigate('/orders');
    } catch (error: any) {
      console.error('Order creation failed:', error);
      dispatch(addToast({
        type: 'error',
        title: 'Order Failed',
        message: error.message || 'Failed to place order. Please try again.'
      }));
    } finally {
      setIsSubmitting(false);
    }
  };

  const orderSummary = {
    subtotal: items.reduce((sum, item) => {
      const price = Number(item.product.salePrice) || Number(item.product.price) || 0;
      return sum + (price * item.quantity);
    }, 0),
    get shippingCost() { return this.subtotal >= 50 ? 0 : 9.99; },
    get tax() { return this.subtotal * 0.08; },
    get total() { return this.subtotal + this.shippingCost + this.tax; }
  };

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div className="bg-[var(--bg-secondary)] border border-white/30 rounded-3xl p-8 max-w-4xl w-full max-h-[90vh] overflow-y-auto shadow-2xl backdrop-blur-xl">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center space-x-4">
            <div className="w-12 h-12 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-2xl flex items-center justify-center shadow-lg">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
              </svg>
            </div>
            <div>
              <h2 className="text-2xl font-bold text-gradient">Complete Your Order</h2>
              <p className="text-[var(--text-secondary)]">Fill in your delivery information</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors p-2 hover:bg-white/10 rounded-xl"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Shipping Information Form */}
          <div className="lg:col-span-2">
            <div className="glass rounded-2xl p-6 border border-white/20">
              <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                  </svg>
                </div>
                <span>Shipping Information</span>
              </h3>

              <form onSubmit={handleSubmit} className="space-y-6">
                {/* Name Fields */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      First Name *
                    </label>
                    <input
                      type="text"
                      value={shippingAddress.firstName}
                      onChange={(e) => handleInputChange('firstName', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.firstName ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter your first name"
                    />
                    {errors.firstName && <p className="text-red-400 text-sm mt-1">{errors.firstName}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Last Name *
                    </label>
                    <input
                      type="text"
                      value={shippingAddress.lastName}
                      onChange={(e) => handleInputChange('lastName', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.lastName ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter your last name"
                    />
                    {errors.lastName && <p className="text-red-400 text-sm mt-1">{errors.lastName}</p>}
                  </div>
                </div>

                {/* Contact Fields */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Email Address *
                    </label>
                    <input
                      type="email"
                      value={shippingAddress.email}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.email ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter your email"
                    />
                    {errors.email && <p className="text-red-400 text-sm mt-1">{errors.email}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      Phone Number *
                    </label>
                    <input
                      type="tel"
                      value={shippingAddress.phone}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.phone ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter your phone number"
                    />
                    {errors.phone && <p className="text-red-400 text-sm mt-1">{errors.phone}</p>}
                  </div>
                </div>

                {/* Address */}
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                    Street Address *
                  </label>
                  <input
                    type="text"
                    value={shippingAddress.address}
                    onChange={(e) => handleInputChange('address', e.target.value)}
                    className={`w-full px-4 py-3 glass rounded-xl border ${errors.address ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                    placeholder="Enter your street address"
                  />
                  {errors.address && <p className="text-red-400 text-sm mt-1">{errors.address}</p>}
                </div>

                {/* City, State, ZIP */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      City *
                    </label>
                    <input
                      type="text"
                      value={shippingAddress.city}
                      onChange={(e) => handleInputChange('city', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.city ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter city"
                    />
                    {errors.city && <p className="text-red-400 text-sm mt-1">{errors.city}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      State *
                    </label>
                    <input
                      type="text"
                      value={shippingAddress.state}
                      onChange={(e) => handleInputChange('state', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.state ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter state"
                    />
                    {errors.state && <p className="text-red-400 text-sm mt-1">{errors.state}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                      ZIP Code *
                    </label>
                    <input
                      type="text"
                      value={shippingAddress.zipCode}
                      onChange={(e) => handleInputChange('zipCode', e.target.value)}
                      className={`w-full px-4 py-3 glass rounded-xl border ${errors.zipCode ? 'border-red-500' : 'border-white/20'} text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300`}
                      placeholder="Enter ZIP code"
                    />
                    {errors.zipCode && <p className="text-red-400 text-sm mt-1">{errors.zipCode}</p>}
                  </div>
                </div>

                {/* Country */}
                <div>
                  <label className="block text-sm font-medium text-[var(--text-primary)] mb-2">
                    Country *
                  </label>
                  <select
                    value={shippingAddress.country}
                    onChange={(e) => handleInputChange('country', e.target.value)}
                    className="w-full px-4 py-3 glass rounded-xl border border-white/20 text-[var(--text-primary)] focus:border-[var(--accent-electric)] focus:outline-none transition-all duration-300"
                  >
                    <option value="United States">United States</option>
                    <option value="Canada">Canada</option>
                    <option value="United Kingdom">United Kingdom</option>
                    <option value="Australia">Australia</option>
                  </select>
                </div>
              </form>
            </div>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="glass rounded-2xl p-6 border border-white/20 sticky top-6">
              <h3 className="text-lg font-semibold text-[var(--text-primary)] mb-6 flex items-center space-x-2">
                <div className="w-6 h-6 bg-gradient-to-br from-[var(--accent-orange)] to-[var(--accent-pink)] rounded-lg flex items-center justify-center">
                  <svg className="w-3 h-3 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                  </svg>
                </div>
                <span>Order Summary</span>
              </h3>

              {/* Order Items */}
              <div className="space-y-4 mb-6">
                {items.map((item) => (
                  <div key={item.product.id} className="flex items-center space-x-3">
                    <div className="w-12 h-12 rounded-lg overflow-hidden bg-white/10 flex-shrink-0">
                      <img
                        src={item.product.images?.[0] || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=48&h=48&fit=crop'}
                        alt={item.product.name}
                        className="w-full h-full object-cover"
                      />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h4 className="text-sm font-medium text-[var(--text-primary)] truncate">
                        {item.product.name}
                      </h4>
                      <p className="text-xs text-[var(--text-secondary)]">
                        Qty: {item.quantity}
                      </p>
                    </div>
                    <div className="text-sm font-semibold text-[var(--accent-electric)]">
                      ${((Number(item.product.salePrice) || Number(item.product.price) || 0) * item.quantity).toFixed(2)}
                    </div>
                  </div>
                ))}
              </div>

              {/* Totals */}
              <div className="space-y-3 border-t border-white/10 pt-4">
                <div className="flex justify-between text-sm text-[var(--text-secondary)]">
                  <span>Subtotal:</span>
                  <span>${orderSummary.subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-sm text-[var(--text-secondary)]">
                  <span>Shipping:</span>
                  <span>{orderSummary.shippingCost === 0 ? 'Free' : `$${orderSummary.shippingCost.toFixed(2)}`}</span>
                </div>
                <div className="flex justify-between text-sm text-[var(--text-secondary)]">
                  <span>Tax:</span>
                  <span>${orderSummary.tax.toFixed(2)}</span>
                </div>
                <div className="flex justify-between text-lg font-bold text-[var(--text-primary)] border-t border-white/10 pt-3">
                  <span>Total:</span>
                  <span className="text-[var(--accent-electric)]">${orderSummary.total.toFixed(2)}</span>
                </div>
              </div>

              {/* Payment Method */}
              <div className="mt-6 p-4 bg-gradient-to-r from-[var(--accent-electric)]/10 to-[var(--accent-purple)]/10 rounded-xl border border-[var(--accent-electric)]/20">
                <div className="flex items-center space-x-3">
                  <div className="w-8 h-8 bg-gradient-to-br from-[var(--accent-electric)] to-[var(--accent-purple)] rounded-lg flex items-center justify-center">
                    <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                    </svg>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-[var(--text-primary)]">Cash on Delivery</p>
                    <p className="text-xs text-[var(--text-secondary)]">Pay when you receive your order</p>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="mt-6 space-y-3">
                <button
                  onClick={handleSubmit}
                  disabled={isSubmitting}
                  className={`w-full py-4 px-6 rounded-2xl font-bold text-lg transition-all duration-300 shadow-xl flex items-center justify-center space-x-3 ${
                    isSubmitting
                      ? 'bg-gray-500 cursor-not-allowed'
                      : 'bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] hover:from-[var(--accent-purple)] hover:to-[var(--accent-pink)] hover:scale-105'
                  } text-white`}
                >
                  {isSubmitting ? (
                    <>
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                      <span>Processing Order...</span>
                    </>
                  ) : (
                    <>
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z" />
                      </svg>
                      <span>Place Order</span>
                    </>
                  )}
                </button>
                <button
                  onClick={onClose}
                  className="w-full py-3 px-6 rounded-xl font-semibold text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-white/10 transition-all duration-300"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CheckoutForm;