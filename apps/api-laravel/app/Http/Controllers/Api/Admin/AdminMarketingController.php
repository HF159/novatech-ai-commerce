<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\User;
use App\Models\CartItem;
use App\Models\Wishlist;
use App\Models\Coupon;
use App\Mail\CustomBusinessEmail;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Mail;
use Illuminate\Support\Facades\Validator;
use Illuminate\Support\Str;

class AdminMarketingController extends Controller
{
    /**
     * @OA\Get(
     *     path="/api/admin/users/with-cart",
     *     summary="Get all users who have items in their cart",
     *     description="Retrieve all users with cart items for marketing purposes",
     *     operationId="getUsersWithCart",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\Response(
     *         response=200,
     *         description="Users with cart items",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="data", type="array", @OA\Items(
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="email", type="string", example="user1@example.com"),
     *                 @OA\Property(property="name", type="string", example="John Doe"),
     *                 @OA\Property(property="cart_items", type="array", @OA\Items(
     *                     @OA\Property(property="id", type="integer", example=1),
     *                     @OA\Property(property="product_id", type="integer", example=5),
     *                     @OA\Property(property="name", type="string", example="iPhone 15 Pro"),
     *                     @OA\Property(property="price", type="number", example=999.99),
     *                     @OA\Property(property="quantity", type="integer", example=1),
     *                     @OA\Property(property="image", type="string", example="iphone-15-pro.jpg"),
     *                     @OA\Property(property="category", type="string", example="Electronics"),
     *                     @OA\Property(property="subtotal", type="number", example=999.99)
     *                 )),
     *                 @OA\Property(property="cart_total", type="number", example=999.99),
     *                 @OA\Property(property="cart_items_count", type="integer", example=1),
     *                 @OA\Property(property="last_cart_activity", type="string", example="2025-07-16T15:30:00.000Z")
     *             )),
     *             @OA\Property(property="total_users", type="integer", example=1)
     *         )
     *     )
     * )
     */
    public function getUsersWithCart()
    {
        $users = User::with(['cartItems.product.category'])
            ->whereHas('cartItems')
            ->get()
            ->map(function ($user) {
                $cartItems = $user->cartItems->map(function ($item) {
                    return [
                        'id' => $item->id,
                        'product_id' => $item->product_id,
                        'name' => $item->product->name,
                        'price' => (float) $item->product->price,
                        'quantity' => $item->quantity,
                        'image' => $item->product->image,
                        'category' => $item->product->category->name ?? 'Uncategorized',
                        'subtotal' => (float) ($item->product->price * $item->quantity)
                    ];
                });

                return [
                    'id' => $user->id,
                    'email' => $user->email,
                    'name' => $user->name,
                    'cart_items' => $cartItems,
                    'cart_total' => (float) $cartItems->sum('subtotal'),
                    'cart_items_count' => $cartItems->count(),
                    'last_cart_activity' => $user->cartItems->max('updated_at')
                ];
            });

        return response()->json([
            'success' => true,
            'data' => $users,
            'total_users' => $users->count()
        ]);
    }

    /**
     * @OA\Get(
     *     path="/api/admin/users/with-wishlist",
     *     summary="Get all users who have items in their wishlist",
     *     description="Retrieve all users with wishlist items for marketing purposes",
     *     operationId="getUsersWithWishlist",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\Response(
     *         response=200,
     *         description="Users with wishlist items",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="data", type="array", @OA\Items(
     *                 @OA\Property(property="id", type="integer", example=2),
     *                 @OA\Property(property="email", type="string", example="user2@example.com"),
     *                 @OA\Property(property="name", type="string", example="Jane Smith"),
     *                 @OA\Property(property="wishlist_items", type="array", @OA\Items(
     *                     @OA\Property(property="id", type="integer", example=3),
     *                     @OA\Property(property="product_id", type="integer", example=12),
     *                     @OA\Property(property="name", type="string", example="MacBook Pro M3"),
     *                     @OA\Property(property="price", type="number", example=1999.99),
     *                     @OA\Property(property="image", type="string", example="macbook-pro-m3.jpg"),
     *                     @OA\Property(property="category", type="string", example="Computers"),
     *                     @OA\Property(property="added_at", type="string", example="2025-07-15T10:20:00.000Z")
     *                 )),
     *                 @OA\Property(property="wishlist_items_count", type="integer", example=1),
     *                 @OA\Property(property="last_wishlist_activity", type="string", example="2025-07-15T10:20:00.000Z")
     *             )),
     *             @OA\Property(property="total_users", type="integer", example=1)
     *         )
     *     )
     * )
     */
    public function getUsersWithWishlist()
    {
        $users = User::with(['wishlist.product.category'])
            ->whereHas('wishlist')
            ->get()
            ->map(function ($user) {
                $wishlistItems = $user->wishlist->map(function ($item) {
                    return [
                        'id' => $item->id,
                        'product_id' => $item->product_id,
                        'name' => $item->product->name,
                        'price' => (float) $item->product->price,
                        'image' => $item->product->image,
                        'category' => $item->product->category->name ?? 'Uncategorized',
                        'added_at' => $item->created_at->toISOString()
                    ];
                });

                return [
                    'id' => $user->id,
                    'email' => $user->email,
                    'name' => $user->name,
                    'wishlist_items' => $wishlistItems,
                    'wishlist_items_count' => $wishlistItems->count(),
                    'last_wishlist_activity' => $user->wishlist->max('updated_at')
                ];
            });

        return response()->json([
            'success' => true,
            'data' => $users,
            'total_users' => $users->count()
        ]);
    }

    /**
     * @OA\Get(
     *     path="/api/admin/users/{user_id}/cart",
     *     summary="Get specific user's cart items",
     *     description="Retrieve cart items for a specific user",
     *     operationId="getUserCart",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="user_id",
     *         in="path",
     *         required=true,
     *         @OA\Schema(type="integer")
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="User's cart items",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="data", type="array", @OA\Items(
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="product_id", type="integer", example=5),
     *                 @OA\Property(property="name", type="string", example="iPhone 15 Pro"),
     *                 @OA\Property(property="price", type="number", example=999.99),
     *                 @OA\Property(property="quantity", type="integer", example=1),
     *                 @OA\Property(property="image", type="string", example="iphone-15-pro.jpg"),
     *                 @OA\Property(property="category", type="string", example="Electronics"),
     *                 @OA\Property(property="subtotal", type="number", example=999.99),
     *                 @OA\Property(property="added_at", type="string", example="2025-07-16T10:30:00.000Z")
     *             )),
     *             @OA\Property(property="user", type="object",
     *                 @OA\Property(property="id", type="integer", example=1),
     *                 @OA\Property(property="email", type="string", example="user@example.com"),
     *                 @OA\Property(property="name", type="string", example="John Doe")
     *             ),
     *             @OA\Property(property="cart_total", type="number", example=999.99),
     *             @OA\Property(property="total_items", type="integer", example=1)
     *         )
     *     )
     * )
     */
    public function getUserCart($userId)
    {
        $user = User::find($userId);
        
        if (!$user) {
            return response()->json([
                'success' => false,
                'error' => 'User not found',
                'code' => 404
            ], 404);
        }

        $cartItems = CartItem::with(['product.category'])
            ->where('user_id', $userId)
            ->get()
            ->map(function ($item) {
                return [
                    'id' => $item->id,
                    'product_id' => $item->product_id,
                    'name' => $item->product->name,
                    'price' => (float) $item->product->price,
                    'quantity' => $item->quantity,
                    'image' => $item->product->image,
                    'category' => $item->product->category->name ?? 'Uncategorized',
                    'subtotal' => (float) ($item->product->price * $item->quantity),
                    'added_at' => $item->created_at->toISOString()
                ];
            });

        return response()->json([
            'success' => true,
            'data' => $cartItems,
            'user' => [
                'id' => $user->id,
                'email' => $user->email,
                'name' => $user->name
            ],
            'cart_total' => (float) $cartItems->sum('subtotal'),
            'total_items' => $cartItems->count()
        ]);
    }

    /**
     * @OA\Get(
     *     path="/api/admin/users/{user_id}/wishlist",
     *     summary="Get specific user's wishlist items",
     *     description="Retrieve wishlist items for a specific user",
     *     operationId="getUserWishlist",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="user_id",
     *         in="path",
     *         required=true,
     *         @OA\Schema(type="integer")
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="User's wishlist items",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="data", type="array", @OA\Items(
     *                 @OA\Property(property="id", type="integer", example=3),
     *                 @OA\Property(property="product_id", type="integer", example=12),
     *                 @OA\Property(property="name", type="string", example="MacBook Pro M3"),
     *                 @OA\Property(property="price", type="number", example=1999.99),
     *                 @OA\Property(property="image", type="string", example="macbook-pro-m3.jpg"),
     *                 @OA\Property(property="category", type="string", example="Computers"),
     *                 @OA\Property(property="added_at", type="string", example="2025-07-15T10:20:00.000Z")
     *             )),
     *             @OA\Property(property="user", type="object",
     *                 @OA\Property(property="id", type="integer", example=2),
     *                 @OA\Property(property="email", type="string", example="user2@example.com"),
     *                 @OA\Property(property="name", type="string", example="Jane Smith")
     *             ),
     *             @OA\Property(property="total_items", type="integer", example=1)
     *         )
     *     )
     * )
     */
    public function getUserWishlist($userId)
    {
        $user = User::find($userId);
        
        if (!$user) {
            return response()->json([
                'success' => false,
                'error' => 'User not found',
                'code' => 404
            ], 404);
        }

        $wishlistItems = $user->wishlist()
            ->with(['product.category'])
            ->get()
            ->map(function ($item) {
                return [
                    'id' => $item->id,
                    'product_id' => $item->product_id,
                    'name' => $item->product->name,
                    'price' => (float) $item->product->price,
                    'image' => $item->product->image,
                    'category' => $item->product->category->name ?? 'Uncategorized',
                    'added_at' => $item->created_at->toISOString()
                ];
            });

        return response()->json([
            'success' => true,
            'data' => $wishlistItems,
            'user' => [
                'id' => $user->id,
                'email' => $user->email,
                'name' => $user->name
            ],
            'total_items' => $wishlistItems->count()
        ]);
    }

    /**
     * @OA\Post(
     *     path="/api/admin/coupons",
     *     summary="Create a new coupon code",
     *     description="Create a new coupon code for marketing campaigns",
     *     operationId="createCoupon",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="code", type="string", example="CART123456"),
     *                 @OA\Property(property="discount_type", type="string", enum={"percentage", "fixed"}, example="percentage"),
     *                 @OA\Property(property="discount_value", type="number", example=10),
     *                 @OA\Property(property="minimum_order_amount", type="number", example=0),
     *                 @OA\Property(property="usage_limit", type="integer", example=1),
     *                 @OA\Property(property="user_email", type="string", example="user@example.com"),
     *                 @OA\Property(property="expires_at", type="string", format="date-time", example="2025-07-23T18:00:00.000Z"),
     *                 @OA\Property(property="is_active", type="boolean", example=true),
     *                 @OA\Property(property="created_by", type="string", example="ai_marketing_system")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=201,
     *         description="Coupon created successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="data", type="object",
     *                 @OA\Property(property="id", type="integer", example=123),
     *                 @OA\Property(property="code", type="string", example="CART123456"),
     *                 @OA\Property(property="discount_type", type="string", example="percentage"),
     *                 @OA\Property(property="discount_value", type="number", example=10),
     *                 @OA\Property(property="minimum_order_amount", type="number", example=0),
     *                 @OA\Property(property="usage_limit", type="integer", example=1),
     *                 @OA\Property(property="user_email", type="string", example="user@example.com"),
     *                 @OA\Property(property="expires_at", type="string", example="2025-07-23T18:00:00.000Z"),
     *                 @OA\Property(property="is_active", type="boolean", example=true),
     *                 @OA\Property(property="created_by", type="string", example="ai_marketing_system"),
     *                 @OA\Property(property="created_at", type="string", example="2025-07-16T18:00:00.000Z")
     *             )
     *         )
     *     )
     * )
     */
    public function createCoupon(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'code' => 'required|string|max:50|unique:coupons,code',
            'discount_type' => 'required|in:percentage,fixed',
            'discount_value' => 'required|numeric|min:0',
            'minimum_order_amount' => 'nullable|numeric|min:0',
            'usage_limit' => 'nullable|integer|min:1',
            'user_email' => 'nullable|email',
            'expires_at' => 'required|date|after:now',
            'is_active' => 'boolean',
            'created_by' => 'nullable|string|max:255'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'success' => false,
                'error' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        // Validate discount amount based on type
        if ($request->discount_type === 'percentage' && $request->discount_value > 100) {
            return response()->json([
                'success' => false,
                'error' => 'Percentage discount cannot exceed 100%'
            ], 400);
        }

        $coupon = Coupon::create([
            'code' => $request->code,
            'discount_type' => $request->discount_type,
            'discount_amount' => $request->discount_value,
            'minimum_order_amount' => $request->minimum_order_amount ?? 0,
            'usage_limit' => $request->usage_limit ?? 1,
            'user_email' => $request->user_email,
            'expires_at' => $request->expires_at,
            'is_active' => $request->is_active ?? true,
            'created_by' => $request->created_by ?? 'admin',
            'used_count' => 0,
            'description' => 'Marketing coupon'
        ]);

        return response()->json([
            'success' => true,
            'data' => [
                'id' => $coupon->id,
                'code' => $coupon->code,
                'discount_type' => $coupon->discount_type,
                'discount_value' => (float) $coupon->discount_amount,
                'minimum_order_amount' => (float) $coupon->minimum_order_amount,
                'usage_limit' => $coupon->usage_limit,
                'user_email' => $coupon->user_email,
                'expires_at' => $coupon->expires_at->toISOString(),
                'is_active' => $coupon->is_active,
                'created_by' => $coupon->created_by,
                'created_at' => $coupon->created_at->toISOString()
            ]
        ], 201);
    }

    /**
     * @OA\Post(
     *     path="/api/admin/emails",
     *     summary="Send marketing email",
     *     description="Send marketing email to a specific user",
     *     operationId="sendMarketingEmail",
     *     tags={"Admin Marketing"},
     *     security={{"sanctum":{}}},
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\MediaType(
     *             mediaType="application/json",
     *             @OA\Schema(
     *                 @OA\Property(property="to", type="string", example="user@example.com"),
     *                 @OA\Property(property="subject", type="string", example="Special offer for your cart items!"),
     *                 @OA\Property(property="content", type="string", example="Dear John,\n\nWe noticed you have some great items in your cart!\n\nHere's a special 10% discount just for you:\n\n**Coupon Code: CART123456**\n\nThis offer expires soon, so don't miss out!\n\nHappy shopping!\nYour Store Team"),
     *                 @OA\Property(property="type", type="string", example="coupon_marketing")
     *             )
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Email sent successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="success", type="boolean", example=true),
     *             @OA\Property(property="message", type="string", example="Email sent successfully"),
     *             @OA\Property(property="data", type="object",
     *                 @OA\Property(property="email_id", type="integer", example=456),
     *                 @OA\Property(property="to", type="string", example="user@example.com"),
     *                 @OA\Property(property="subject", type="string", example="Special offer for your cart items!"),
     *                 @OA\Property(property="sent_at", type="string", example="2025-07-16T18:00:00.000Z")
     *             )
     *         )
     *     )
     * )
     */
    public function sendMarketingEmail(Request $request)
    {
        $validator = Validator::make($request->all(), [
            'to' => 'required|email',
            'subject' => 'required|string|max:255',
            'content' => 'required|string|max:10000',
            'type' => 'nullable|string|max:100'
        ]);

        if ($validator->fails()) {
            return response()->json([
                'success' => false,
                'error' => 'Validation error',
                'errors' => $validator->errors()
            ], 400);
        }

        $toEmail = $request->to;
        $subject = $request->subject;
        $content = $request->content;
        $type = $request->type ?? 'marketing';

        // Find recipient name if user exists
        $user = User::where('email', $toEmail)->first();
        $recipientName = $user ? $user->name : 'Valued Customer';

        try {
            Mail::to($toEmail)->send(new CustomBusinessEmail(
                $subject,
                $content,
                $recipientName,
                config('app.name', 'Laravel E-commerce')
            ));

            // Generate a mock email ID for response
            $emailId = rand(100, 999999);

            return response()->json([
                'success' => true,
                'message' => 'Email sent successfully',
                'data' => [
                    'email_id' => $emailId,
                    'to' => $toEmail,
                    'subject' => $subject,
                    'sent_at' => now()->toISOString()
                ]
            ]);
        } catch (\Exception $e) {
            \Log::error('Failed to send marketing email to ' . $toEmail . ': ' . $e->getMessage());
            return response()->json([
                'success' => false,
                'error' => 'Failed to send email',
                'code' => 500
            ], 500);
        }
    }
}