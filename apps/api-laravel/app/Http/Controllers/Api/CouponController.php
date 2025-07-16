<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Services\CouponService;
use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Auth;

/**
 * @OA\Tag(
 *     name="Coupons",
 *     description="Coupon validation and application endpoints"
 * )
 */
class CouponController extends Controller
{
    protected CouponService $couponService;

    public function __construct(CouponService $couponService)
    {
        $this->couponService = $couponService;
    }

    /**
     * @OA\Post(
     *     path="/api/coupons/validate",
     *     summary="Validate a coupon code",
     *     tags={"Coupons"},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\JsonContent(
     *             required={"code"},
     *             @OA\Property(property="code", type="string", example="SAVE20")
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Coupon validation result",
     *         @OA\JsonContent(
     *             @OA\Property(property="valid", type="boolean"),
     *             @OA\Property(property="message", type="string"),
     *             @OA\Property(property="coupon", type="object")
     *         )
     *     )
     * )
     */
    public function validateCoupon(Request $request): JsonResponse
    {
        $request->validate([
            'code' => 'required|string|max:50'
        ]);

        $result = $this->couponService->validateCoupon($request->code);

        if ($result['valid']) {
            $result['coupon'] = $this->couponService->getCouponSummary($result['coupon']);
        }

        return response()->json($result);
    }

    /**
     * @OA\Post(
     *     path="/api/coupons/apply",
     *     summary="Apply coupon to cart",
     *     tags={"Coupons"},
     *     security={{"sanctum": {}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\JsonContent(
     *             required={"code"},
     *             @OA\Property(property="code", type="string", example="SAVE20")
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Coupon applied successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="valid", type="boolean"),
     *             @OA\Property(property="message", type="string"),
     *             @OA\Property(property="coupon", type="object"),
     *             @OA\Property(property="discount_amount", type="number"),
     *             @OA\Property(property="subtotal", type="number"),
     *             @OA\Property(property="final_total", type="number")
     *         )
     *     ),
     *     @OA\Response(
     *         response=401,
     *         description="Unauthorized"
     *     )
     * )
     */
    public function applyCoupon(Request $request): JsonResponse
    {
        $request->validate([
            'code' => 'required|string|max:50'
        ]);

        $userId = Auth::id();
        $result = $this->couponService->applyCouponToCart($userId, $request->code);

        if ($result['valid']) {
            $result['coupon'] = $this->couponService->getCouponSummary($result['coupon']);
            
            // Store applied coupon in session for checkout
            session(['applied_coupon' => [
                'code' => $request->code,
                'coupon_id' => $result['coupon']['id'],
                'discount_amount' => $result['discount_amount'],
                'discount_type' => $result['coupon']['discount_type']
            ]]);
        }

        return response()->json($result);
    }

    /**
     * @OA\Delete(
     *     path="/api/coupons/remove",
     *     summary="Remove applied coupon from cart",
     *     tags={"Coupons"},
     *     security={{"sanctum": {}}},
     *     @OA\Response(
     *         response=200,
     *         description="Coupon removed successfully"
     *     ),
     *     @OA\Response(
     *         response=401,
     *         description="Unauthorized"
     *     )
     * )
     */
    public function removeCoupon(): JsonResponse
    {
        // Clear coupon from session
        session()->forget('applied_coupon');

        return response()->json([
            'success' => true,
            'message' => 'Coupon removed successfully.'
        ]);
    }

    /**
     * @OA\Get(
     *     path="/api/coupons/applied",
     *     summary="Get currently applied coupon",
     *     tags={"Coupons"},
     *     security={{"sanctum": {}}},
     *     @OA\Response(
     *         response=200,
     *         description="Currently applied coupon",
     *         @OA\JsonContent(
     *             @OA\Property(property="has_coupon", type="boolean"),
     *             @OA\Property(property="coupon", type="object")
     *         )
     *     )
     * )
     */
    public function getAppliedCoupon(): JsonResponse
    {
        $appliedCoupon = session('applied_coupon');

        if (!$appliedCoupon) {
            return response()->json([
                'has_coupon' => false,
                'coupon' => null
            ]);
        }

        return response()->json([
            'has_coupon' => true,
            'coupon' => $appliedCoupon
        ]);
    }

    /**
     * @OA\Get(
     *     path="/api/coupons/active",
     *     summary="Get all active coupons",
     *     tags={"Coupons"},
     *     @OA\Response(
     *         response=200,
     *         description="List of active coupons",
     *         @OA\JsonContent(
     *             type="array",
     *             @OA\Items(type="object")
     *         )
     *     )
     * )
     */
    public function getActiveCoupons(): JsonResponse
    {
        $coupons = $this->couponService->getActiveCoupons();
        
        $couponSummaries = $coupons->map(function ($coupon) {
            return $this->couponService->getCouponSummary($coupon);
        });

        return response()->json([
            'coupons' => $couponSummaries
        ]);
    }
}