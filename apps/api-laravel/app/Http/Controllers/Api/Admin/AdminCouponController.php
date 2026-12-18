<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\Coupon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Validator;
use Illuminate\Support\Str;

class AdminCouponController extends Controller
{
    /**
     * @OA\Post(
     *     path="/api/admin/coupons/create",
     *     summary="Create a custom coupon",
     *     description="Create a custom coupon with specific parameters for AI email integration",
     *     operationId="createCustomCoupon",
     *     tags={"Admin Coupon"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="code", type="string", example="WELCOME20", description="Coupon code (optional, will be auto-generated if not provided)"),
     *                 @OA\Property(property="discount_type", type="string", enum={"percentage", "fixed"}, example="percentage"),
     *                 @OA\Property(property="discount_amount", type="number", example=20.00),
     *                 @OA\Property(property="usage_limit", type="integer", example=1, description="Number of times this coupon can be used"),
     *                 @OA\Property(property="expires_at", type="string", format="date-time", example="2024-12-31 23:59:59", description="Expiration date and time"),
     *                 @OA\Property(property="description", type="string", example="Welcome discount for new customers")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=201,
     *         description="Coupon created successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="message", type="string", example="Coupon created successfully"),
     *             @OA\Property(property="coupon", type="object",
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="code", type="string", example="WELCOME20"),
     *                 @OA\Property(property="discount_type", type="string", example="percentage"),
     *                 @OA\Property(property="discount_amount", type="number", example=20.00),
     *                 @OA\Property(property="usage_limit", type="integer", example=1),
     *                 @OA\Property(property="expires_at", type="string", example="2024-12-31 23:59:59"),
     *                 @OA\Property(property="description", type="string", example="Welcome discount for new customers")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=400,
     *         description="Bad request"
     *     ),
     *     @OA\Response(
     *         response=401,
     *         description="Unauthorized"
     *     ),
     *     @OA\Response(
     *         response=403,
     *         description="Forbidden - Admin access required"
     *     )
     * )
     */
    public function createCustomCoupon(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'code' => 'nullable|string|max:50|unique:coupons,code',
            'discount_type' => 'required|in:percentage,fixed',
            'discount_amount' => 'required|numeric|min:0',
            'usage_limit' => 'nullable|integer|min:1',
            'expires_at' => 'nullable|date|after:now',
            'description' => 'nullable|string|max:1000'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        // Auto-generate coupon code if not provided
        $code = $request->code;
        if (!$code) {
            do {
                $code = strtoupper(Str::random(8));
            } while (Coupon::where('code', $code)->exists());
        }

        // Validate discount amount based on type
        if ($request->discount_type === 'percentage' && $request->discount_amount > 100) {
            return response()->json([
                'message' => 'Percentage discount cannot exceed 100%'
            ], 400);
        }

        $coupon = Coupon::create([
            'code' => $code,
            'discount_type' => $request->discount_type,
            'discount_amount' => $request->discount_amount,
            'usage_limit' => $request->usage_limit ?? 1, // Default to single use
            'expires_at' => $request->expires_at,
            'description' => $request->description,
            'is_active' => true,
            'used_count' => 0
        ]);

        return response()->json([
            'message' => 'Coupon created successfully',
            'coupon' => $coupon
        ], 201);
    }

    /**
     * @OA\Post(
     *     path="/api/admin/coupons/quick-create",
     *     summary="Quick create a single-use coupon",
     *     description="Quickly create a single-use coupon with minimal parameters - perfect for AI integration",
     *     operationId="quickCreateCoupon",
     *     tags={"Admin Coupon"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="discount_amount", type="number", example=15.00),
     *                 @OA\Property(property="discount_type", type="string", enum={"percentage", "fixed"}, example="percentage", description="Default: percentage"),
     *                 @OA\Property(property="expires_in_hours", type="integer", example=24, description="Hours from now until expiration (default: 24)"),
     *                 @OA\Property(property="description", type="string", example="Special AI-generated offer")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=201,
     *         description="Coupon created successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="message", type="string", example="Quick coupon created successfully"),
     *             @OA\Property(property="coupon", type="object",
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="code", type="string", example="ABC123DE"),
     *                 @OA\Property(property="discount_type", type="string", example="percentage"),
     *                 @OA\Property(property="discount_amount", type="number", example=15.00),
     *                 @OA\Property(property="usage_limit", type="integer", example=1),
     *                 @OA\Property(property="expires_at", type="string", example="2024-07-16 14:30:00")
     *             )
     *         )
     *     )
     * )
     */
    public function quickCreateCoupon(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'discount_amount' => 'required|numeric|min:0',
            'discount_type' => 'nullable|in:percentage,fixed',
            'expires_in_hours' => 'nullable|integer|min:1|max:8760', // Max 1 year
            'description' => 'nullable|string|max:500'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        $discountType = $request->discount_type ?? 'percentage';
        $expiresInHours = (int)($request->expires_in_hours ?? 24);

        // Validate discount amount based on type
        if ($discountType === 'percentage' && $request->discount_amount > 100) {
            return response()->json([
                'message' => 'Percentage discount cannot exceed 100%'
            ], 400);
        }

        // Generate unique coupon code
        do {
            $code = strtoupper(Str::random(8));
        } while (Coupon::where('code', $code)->exists());

        $coupon = Coupon::create([
            'code' => $code,
            'discount_type' => $discountType,
            'discount_amount' => $request->discount_amount,
            'usage_limit' => 1, // Always single use for quick create
            'expires_at' => now()->addHours($expiresInHours),
            'description' => $request->description,
            'is_active' => true,
            'used_count' => 0
        ]);

        return response()->json([
            'message' => 'Quick coupon created successfully',
            'coupon' => $coupon
        ], 201);
    }

    /**
     * @OA\Get(
     *     path="/api/admin/coupons",
     *     summary="Get all coupons",
     *     description="Get list of all coupons with pagination and filtering",
     *     operationId="getCoupons",
     *     tags={"Admin Coupon"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="page",
     *         in="query",
     *         description="Page number",
     *         required=false,
     *         @OA\Schema(type="integer", default=1)
     *     ),
     *     @OA\Parameter(
     *         name="per_page",
     *         in="query",
     *         description="Items per page",
     *         required=false,
     *         @OA\Schema(type="integer", default=15)
     *     ),
     *     @OA\Parameter(
     *         name="status",
     *         in="query",
     *         description="Filter by status",
     *         required=false,
     *         @OA\Schema(type="string", enum={"active", "expired", "used_up"})
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="List of coupons",
     *         @OA\JsonContent(
     *             @OA\Property(property="coupons", type="object",
     *                 @OA\Property(property="data", type="array", @OA\Items(type="object")),
     *                 @OA\Property(property="current_page", type="integer"),
     *                 @OA\Property(property="per_page", type="integer"),
     *                 @OA\Property(property="total", type="integer")
     *             )
     *         )
     *     )
     * )
     */
    public function index(Request $request)
    {
        $perPage = $request->get('per_page', 15);
        $status = $request->get('status');
        
        $query = Coupon::query();
        
        if ($status) {
            switch ($status) {
                case 'active':
                    $query->where('is_active', true)
                          ->where(function($q) {
                              $q->whereNull('expires_at')
                                ->orWhere('expires_at', '>', now());
                          })
                          ->where(function($q) {
                              $q->whereNull('usage_limit')
                                ->orWhereRaw('used_count < usage_limit');
                          });
                    break;
                case 'expired':
                    $query->where('expires_at', '<', now());
                    break;
                case 'used_up':
                    $query->whereNotNull('usage_limit')
                          ->whereRaw('used_count >= usage_limit');
                    break;
            }
        }
        
        $coupons = $query->orderBy('created_at', 'desc')->paginate($perPage);
        
        return response()->json([
            'coupons' => $coupons
        ]);
    }

    /**
     * @OA\Delete(
     *     path="/api/admin/coupons/{id}",
     *     summary="Delete a coupon",
     *     description="Delete a specific coupon",
     *     operationId="deleteCoupon",
     *     tags={"Admin Coupon"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="id",
     *         in="path",
     *         required=true,
     *         @OA\Schema(type="integer")
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Coupon deleted successfully"
     *     ),
     *     @OA\Response(
     *         response=404,
     *         description="Coupon not found"
     *     )
     * )
     */
    public function destroy($id)
    {
        $coupon = Coupon::find($id);
        
        if (!$coupon) {
            return response()->json([
                'message' => 'Coupon not found'
            ], 404);
        }
        
        $coupon->delete();
        
        return response()->json([
            'message' => 'Coupon deleted successfully'
        ]);
    }
}