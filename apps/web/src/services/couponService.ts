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

  /**
   * Get all coupons (Admin only)
   */
  async getAllCoupons(page: number = 1, perPage: number = 15, status?: string): Promise<{ coupons: { data: Coupon[]; current_page: number; per_page: number; total: number } }> {
    try {
      const params = new URLSearchParams({
        page: page.toString(),
        per_page: perPage.toString()
      });
      
      if (status) {
        params.append('status', status);
      }

      const response = await api.get(`/admin/coupons?${params.toString()}`);
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to fetch coupons');
    }
  }

  /**
   * Create a custom coupon (Admin only)
   */
  async createCoupon(couponData: {
    code?: string;
    discount_type: 'percentage' | 'fixed';
    discount_amount: number;
    usage_limit?: number;
    expires_at?: string;
    description?: string;
  }): Promise<{ message: string; coupon: Coupon }> {
    try {
      const response = await api.post('/admin/coupons/create', couponData);
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to create coupon');
    }
  }

  /**
   * Quick create a single-use coupon (Admin only)
   */
  async quickCreateCoupon(couponData: {
    discount_amount: number;
    discount_type?: 'percentage' | 'fixed';
    expires_in_hours?: number;
    description?: string;
  }): Promise<{ message: string; coupon: Coupon }> {
    try {
      const response = await api.post('/admin/coupons/quick-create', couponData);
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to create quick coupon');
    }
  }

  /**
   * Delete a coupon (Admin only)
   */
  async deleteCoupon(id: number): Promise<{ message: string }> {
    try {
      const response = await api.delete(`/admin/coupons/${id}`);
      return response.data;
    } catch (error: any) {
      throw new Error(error.response?.data?.message || 'Failed to delete coupon');
    }
  }
}

export const couponService = new CouponService();