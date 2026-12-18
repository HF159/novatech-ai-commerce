import React, { useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store';
import { applyCoupon, removeCoupon } from '../../store/slices/cartSlice';
import { addToast } from '../../store/slices/uiSlice';

const CouponInput: React.FC = () => {
  const dispatch = useAppDispatch();
  const { appliedCoupon, discountAmount, isLoading } = useAppSelector((state) => state.cart);
  const [couponCode, setCouponCode] = useState('');
  const [isApplying, setIsApplying] = useState(false);

  const handleApplyCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!couponCode.trim()) {
      dispatch(addToast({
        type: 'error',
        title: 'Invalid Coupon',
        message: 'Please enter a coupon code.',
      }));
      return;
    }

    setIsApplying(true);
    try {
      const result = await dispatch(applyCoupon(couponCode.trim()));
      
      if (applyCoupon.fulfilled.match(result)) {
        dispatch(addToast({
          type: 'success',
          title: 'Coupon Applied',
          message: `Coupon "${couponCode}" has been applied successfully!`,
        }));
        setCouponCode('');
      } else {
        dispatch(addToast({
          type: 'error',
          title: 'Invalid Coupon',
          message: result.payload as string,
        }));
      }
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to apply coupon',
      }));
    } finally {
      setIsApplying(false);
    }
  };

  const handleRemoveCoupon = async () => {
    try {
      await dispatch(removeCoupon());
      dispatch(addToast({
        type: 'info',
        title: 'Coupon Removed',
        message: 'Coupon has been removed from your cart.',
      }));
    } catch (error: any) {
      dispatch(addToast({
        type: 'error',
        title: 'Error',
        message: error.message || 'Failed to remove coupon',
      }));
    }
  };

  return (
    <div className="bg-[var(--bg-card)] border border-white/10 rounded-xl p-6 space-y-4">
      <h3 className="text-lg font-semibold text-[var(--text-primary)] flex items-center">
        <svg className="w-5 h-5 mr-2 text-[var(--accent-electric)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.99 1.99 0 013 12V7a4 4 0 014-4z" />
        </svg>
        Coupon Code
      </h3>

      {appliedCoupon ? (
        <div className="space-y-3">
          <div className="flex items-center justify-between bg-green-500/10 border border-green-500/20 rounded-lg p-3">
            <div className="flex items-center">
              <svg className="w-5 h-5 text-green-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <div>
                <p className="font-medium text-green-400">
                  Coupon Applied: {appliedCoupon.code}
                </p>
                <p className="text-sm text-green-300">
                  Discount: ${discountAmount.toFixed(2)}
                </p>
              </div>
            </div>
            <button
              onClick={handleRemoveCoupon}
              disabled={isLoading}
              className="text-red-400 hover:text-red-300 p-1 rounded-full hover:bg-red-500/10 transition-colors"
              title="Remove coupon"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>
      ) : (
        <form onSubmit={handleApplyCoupon} className="space-y-3">
          <div className="flex space-x-2">
            <input
              type="text"
              value={couponCode}
              onChange={(e) => setCouponCode(e.target.value.toUpperCase())}
              placeholder="Enter coupon code"
              className="flex-1 px-4 py-2 bg-[var(--bg-secondary)] border border-white/20 rounded-lg text-[var(--text-primary)] placeholder-[var(--text-secondary)] focus:outline-none focus:border-[var(--accent-electric)] focus:ring-1 focus:ring-[var(--accent-electric)]"
              disabled={isApplying || isLoading}
            />
            <button
              type="submit"
              disabled={isApplying || isLoading || !couponCode.trim()}
              className="px-6 py-2 bg-gradient-to-r from-[var(--accent-electric)] to-[var(--accent-purple)] text-white font-medium rounded-lg hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100"
            >
              {isApplying ? (
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 border-2 border-white/20 border-t-white rounded-full animate-spin"></div>
                  <span>Applying...</span>
                </div>
              ) : (
                'Apply'
              )}
            </button>
          </div>
          <p className="text-sm text-[var(--text-secondary)]">
            Have a coupon code? Enter it above to save on your order.
          </p>
        </form>
      )}
    </div>
  );
};

export default CouponInput;