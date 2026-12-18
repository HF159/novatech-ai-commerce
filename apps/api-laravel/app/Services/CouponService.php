<?php

namespace App\Services;

use App\Models\Coupon;
use App\Models\CartItem;
use Illuminate\Support\Collection;
use Carbon\Carbon;

class CouponService
{
    /**
     * Validate a coupon code
     */
    public function validateCoupon(string $code): array
    {
        $coupon = Coupon::where('code', $code)->first();

        if (!$coupon) {
            return [
                'valid' => false,
                'message' => 'Coupon code not found.',
                'coupon' => null
            ];
        }

        // Check if coupon is active
        if (!$coupon->is_active) {
            return [
                'valid' => false,
                'message' => 'This coupon is no longer active.',
                'coupon' => null
            ];
        }

        // Check if coupon is expired
        if ($coupon->expires_at && Carbon::now()->isAfter($coupon->expires_at)) {
            return [
                'valid' => false,
                'message' => 'This coupon has expired.',
                'coupon' => null
            ];
        }

        // Check usage limit
        if ($coupon->usage_limit && $coupon->used_count >= $coupon->usage_limit) {
            return [
                'valid' => false,
                'message' => 'This coupon has reached its usage limit.',
                'coupon' => null
            ];
        }

        return [
            'valid' => true,
            'message' => 'Coupon is valid.',
            'coupon' => $coupon
        ];
    }

    /**
     * Calculate discount amount for a given subtotal
     */
    public function calculateDiscount(Coupon $coupon, float $subtotal): float
    {
        if ($coupon->discount_type === 'percentage') {
            return round(($subtotal * $coupon->discount_amount) / 100, 2);
        } elseif ($coupon->discount_type === 'fixed') {
            return min($coupon->discount_amount, $subtotal);
        }

        return 0;
    }

    /**
     * Apply coupon to user's cart
     */
    public function applyCouponToCart(int $userId, string $couponCode): array
    {
        // Validate coupon
        $validation = $this->validateCoupon($couponCode);
        if (!$validation['valid']) {
            return $validation;
        }

        $coupon = $validation['coupon'];

        // Get cart items
        $cartItems = CartItem::where('user_id', $userId)
            ->with('product')
            ->get();

        if ($cartItems->isEmpty()) {
            return [
                'valid' => false,
                'message' => 'Cannot apply coupon to empty cart.',
                'coupon' => null
            ];
        }

        // Calculate cart subtotal
        $subtotal = $cartItems->sum(function ($item) {
            return $item->product->price * $item->quantity;
        });

        // Calculate discount
        $discountAmount = $this->calculateDiscount($coupon, $subtotal);

        return [
            'valid' => true,
            'message' => 'Coupon applied successfully.',
            'coupon' => $coupon,
            'discount_amount' => $discountAmount,
            'subtotal' => $subtotal,
            'final_total' => $subtotal - $discountAmount
        ];
    }

    /**
     * Get coupon summary for display
     */
    public function getCouponSummary(Coupon $coupon): array
    {
        return [
            'id' => $coupon->id,
            'code' => $coupon->code,
            'description' => $coupon->description,
            'discount_type' => $coupon->discount_type,
            'discount_amount' => $coupon->discount_amount,
            'formatted_discount' => $coupon->discount_type === 'percentage' 
                ? $coupon->discount_amount . '%' 
                : '$' . number_format($coupon->discount_amount, 2),
            'expires_at' => $coupon->expires_at?->format('Y-m-d H:i:s'),
            'usage_limit' => $coupon->usage_limit,
            'used_count' => $coupon->used_count,
            'remaining_uses' => $coupon->usage_limit ? $coupon->usage_limit - $coupon->used_count : null
        ];
    }

    /**
     * Increment coupon usage count
     */
    public function incrementCouponUsage(Coupon $coupon): void
    {
        $coupon->increment('used_count');
    }

    /**
     * Check if coupon can be applied to order
     */
    public function canApplyCouponToOrder(Coupon $coupon, float $orderTotal): bool
    {
        $validation = $this->validateCoupon($coupon->code);
        return $validation['valid'] && $orderTotal > 0;
    }

    /**
     * Get all active coupons for user display
     */
    public function getActiveCoupons(): Collection
    {
        return Coupon::where('is_active', true)
            ->where(function ($query) {
                $query->whereNull('expires_at')
                    ->orWhere('expires_at', '>', Carbon::now());
            })
            ->where(function ($query) {
                $query->whereNull('usage_limit')
                    ->orWhereColumn('used_count', '<', 'usage_limit');
            })
            ->orderBy('created_at', 'desc')
            ->get();
    }
}