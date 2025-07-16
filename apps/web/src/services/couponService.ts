import { api } from './api';

export interface Coupon {
  id: number;
  code: string;
  description: string;
  discount_type: 'percentage' | 'fixed';
  discount_amount: number;
  formatted_discount: string;
  expires_at: string | null;
  usage_limit: number | null;
  used_count: number;
  remaining_uses: number | null;
}

export interface CouponValidationResponse {
  valid: boolean;
  message: string;
  coupon: Coupon | null;
}

export interface AppliedCoupon {
  code: string;
  coupon_id: number;
  discount_amount: number;
  discount_type: 'percentage' | 'fixed';
}

export interface CouponApplicationResponse {
  valid: boolean;
  message: string;
  coupon?: Coupon;
  discount_amount?: number;
  subtotal?: number;
  final_total?: number;
}

class CouponService {
  /**
   * Validate a coupon code
   */
  async validateCoupon(code: string): Promise<CouponValidationResponse> {
    try {
      const response = await api.post('/coupons/validate', { code });
      return response.data;
    } catch (error: any) {
      return {
        valid: false,
        message: error.response?.data?.message || 'Failed to validate coupon',
        coupon: null
      };
    }
  }

  /**
   * Apply a coupon to the cart
   */
  async applyCoupon(code: string): Promise<CouponApplicationResponse> {
    try {
      const response = await api.post('/coupons/apply', { code });
      return response.data;
    } catch (error: any) {
      return {
        valid: false,
        message: error.response?.data?.message || 'Failed to apply coupon'
      };
    }
  }

  /**
   * Remove applied coupon from cart
   */
  async removeCoupon(): Promise<{ success: boolean; message: string }> {
    try {
      const response = await api.delete('/coupons/remove');
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to remove coupon');
    }
  }

  /**
   * Get currently applied coupon
   */
  async getAppliedCoupon(): Promise<{ has_coupon: boolean; coupon: AppliedCoupon | null }> {
    try {
      const response = await api.get('/coupons/applied');
      return response.data;
    } catch (error: any) {
      return {
        has_coupon: false,
        coupon: null
      };
    }
  }

  /**
   * Get all active coupons
   */
  async getActiveCoupons(): Promise<{ coupons: Coupon[] }> {
    try {
      const response = await api.get('/coupons/active');
      return response.data;
    } catch (error: any) {
      return {
        coupons: []
      };
    }
  }

  /**
   * Calculate discount amount for display purposes
   */
  calculateDiscount(coupon: Coupon, subtotal: number): number {
    if (coupon.discount_type === 'percentage') {
      return (subtotal * coupon.discount_amount) / 100;
    } else {
      return Math.min(coupon.discount_amount, subtotal);
    }
  }
}

export const couponService = new CouponService();