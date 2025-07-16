import { api } from './api';

export interface Coupon {
  id: string;
  code: string;
  type: 'percentage' | 'fixed';
  value: number;
  minimum_amount?: number;
  maximum_discount?: number;
  usage_limit?: number;
  used_count: number;
  expires_at?: string;
  is_active: boolean;
}

export interface CouponValidationResponse {
  valid: boolean;
  coupon?: Coupon;
  discount_amount?: number;
  message?: string;
}

class CouponService {
  async validateCoupon(code: string, subtotal: number): Promise<CouponValidationResponse> {
    try {
      const response = await api.post('/coupons/validate', {
        code: code.toUpperCase(),
        subtotal
      });
      return response.data;
    } catch (error: any) {
      return {
        valid: false,
        message: error.response?.data?.message || 'Invalid coupon code'
      };
    }
  }

  async applyCoupon(code: string): Promise<Coupon> {
    try {
      const response = await api.post('/coupons/apply', {
        code: code.toUpperCase()
      });
      return response.data.coupon;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to apply coupon');
    }
  }

  async removeCoupon(): Promise<void> {
    try {
      await api.delete('/coupons/remove');
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to remove coupon');
    }
  }

  calculateDiscount(coupon: Coupon, subtotal: number): number {
    if (coupon.minimum_amount && subtotal < coupon.minimum_amount) {
      return 0;
    }

    let discount = 0;
    if (coupon.type === 'percentage') {
      discount = (subtotal * coupon.value) / 100;
    } else {
      discount = coupon.value;
    }

    // Apply maximum discount limit if set
    if (coupon.maximum_discount && discount > coupon.maximum_discount) {
      discount = coupon.maximum_discount;
    }

    return Math.min(discount, subtotal); // Can't discount more than subtotal
  }
}

export const couponService = new CouponService();