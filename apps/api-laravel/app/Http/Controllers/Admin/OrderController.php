<?php

/**
 * Admin Order Controller - Handles order management for administrators
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/app/Http/Controllers/Admin/OrderController.php
 */

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\Order;
use App\Models\User;
use Illuminate\Http\Request;
use Illuminate\Http\Response;
use Illuminate\Support\Facades\Validator;
use Carbon\Carbon;

class OrderController extends Controller
{
    /**
     * @OA\Get(
     *     path="/api/admin/orders",
     *     summary="Get all orders for admin",
     *     description="Retrieve all orders with filtering, searching, and pagination for admin management",
     *     operationId="getAdminOrders",
     *     tags={"Admin - Orders"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="status",
     *         in="query",
     *         description="Filter by order status",
     *         required=false,
     *         @OA\Schema(type="string", enum={"pending", "processing", "shipped", "delivered", "cancelled"}, example="pending")
     *     ),
     *     @OA\Parameter(
     *         name="user_id",
     *         in="query",
     *         description="Filter by user ID",
     *         required=false,
     *         @OA\Schema(type="integer", example=1)
     *     ),
     *     @OA\Parameter(
     *         name="search",
     *         in="query",
     *         description="Search by order number, user name, or email",
     *         required=false,
     *         @OA\Schema(type="string", example="ORD-2023")
     *     ),
     *     @OA\Parameter(
     *         name="date_from",
     *         in="query",
     *         description="Filter orders from date",
     *         required=false,
     *         @OA\Schema(type="string", format="date", example="2023-01-01")
     *     ),
     *     @OA\Parameter(
     *         name="date_to",
     *         in="query",
     *         description="Filter orders to date",
     *         required=false,
     *         @OA\Schema(type="string", format="date", example="2023-12-31")
     *     ),
     *     @OA\Parameter(
     *         name="per_page",
     *         in="query",
     *         description="Items per page",
     *         required=false,
     *         @OA\Schema(type="integer", minimum=1, maximum=100, example=20)
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Orders retrieved successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="data", type="array",
     *                 @OA\Items(
     *                     @OA\Property(property="id", type="integer", example=1),
     *                     @OA\Property(property="order_number", type="string", example="ORD-2023-001"),
     *                     @OA\Property(property="status", type="string", example="pending"),
     *                     @OA\Property(property="total_amount", type="number", format="float", example=299.98),
     *                     @OA\Property(property="created_at", type="string", format="date-time"),
     *                     @OA\Property(property="user", type="object",
     *                         @OA\Property(property="id", type="integer", example=1),
     *                         @OA\Property(property="name", type="string", example="John Doe"),
     *                         @OA\Property(property="email", type="string", example="john@example.com")
     *                     )
     *                 )
     *             ),
     *             @OA\Property(property="statistics", type="object",
     *                 @OA\Property(property="total_orders", type="integer", example=150),
     *                 @OA\Property(property="total_revenue", type="number", format="float", example=15000.50)
     *             )
     *         )
     *     ),
     *     @OA\Response(response=401, description="Unauthenticated"),
     *     @OA\Response(response=403, description="Unauthorized - Admin access required")
     * )
     */
    public function index(Request $request)
    {
        // Validate query parameters
        $validator = Validator::make($request->all(), [
            'status' => ['sometimes', 'in:pending,processing,shipped,delivered,cancelled'],
            'user_id' => ['sometimes', 'integer', 'exists:users,id'],
            'date_from' => ['sometimes', 'date'],
            'date_to' => ['sometimes', 'date', 'after_or_equal:date_from'],
            'min_amount' => ['sometimes', 'numeric', 'min:0'],
            'max_amount' => ['sometimes', 'numeric', 'min:0'],
            'search' => ['sometimes', 'string', 'max:255'],
            'sort_by' => ['sometimes', 'in:created_at,total_amount,order_number'],
            'sort_direction' => ['sometimes', 'in:asc,desc'],
            'per_page' => ['sometimes', 'integer', 'min:1', 'max:100'],
            'page' => ['sometimes', 'integer', 'min:1'],
            'limit' => ['sometimes', 'integer', 'min:1', 'max:100']
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation failed',
                'errors' => $validator->errors()
            ], Response::HTTP_UNPROCESSABLE_ENTITY);
        }

        try {
            // Build query with relationships
            $query = Order::with(['user', 'orderItems.product.category'])
                         ->withCount('orderItems');

            // Apply status filter
            if ($request->has('status')) {
                $query->status($request->status);
            }

            // Apply user filter
            if ($request->has('user_id')) {
                $query->byUser($request->user_id);
            }

            // Apply date range filter
            if ($request->has('date_from')) {
                $query->where('created_at', '>=', Carbon::parse($request->date_from)->startOfDay());
            }
            if ($request->has('date_to')) {
                $query->where('created_at', '<=', Carbon::parse($request->date_to)->endOfDay());
            }

            // Apply amount range filter
            if ($request->has('min_amount')) {
                $query->where('total_amount', '>=', $request->min_amount);
            }
            if ($request->has('max_amount')) {
                $query->where('total_amount', '<=', $request->max_amount);
            }

            // Apply search filter (order number, user name, or email)
            if ($request->has('search') && !empty($request->search)) {
                $search = $request->search;
                $query->where(function ($q) use ($search) {
                    $q->where('order_number', 'LIKE', "%{$search}%")
                      ->orWhereHas('user', function ($userQuery) use ($search) {
                          $userQuery->where('name', 'LIKE', "%{$search}%")
                                   ->orWhere('firstName', 'LIKE', "%{$search}%")
                                   ->orWhere('lastName', 'LIKE', "%{$search}%")
                                   ->orWhere('email', 'LIKE', "%{$search}%");
                      });
                });
            }

            // Apply sorting
            $sortBy = $request->get('sort_by', 'created_at');
            $sortDirection = $request->get('sort_direction', 'desc');
            $query->orderBy($sortBy, $sortDirection);

            // Paginate results - handle both 'per_page' and 'limit' parameters
            $perPage = $request->get('per_page', $request->get('limit', 20));
            $orders = $query->paginate($perPage);

            // Calculate statistics
            $stats = $this->calculateStatistics($request);

            // Transform orders to match React admin service expectations
            $transformedOrders = collect($orders->items())->map(function($order) {
                return [
                    'id' => $order->id,
                    'order_number' => $order->order_number,
                    'status' => $order->status,
                    'total' => $order->total_amount, // React expects 'total'
                    'subtotal' => $order->subtotal ?? ($order->total_amount * 0.85), // Estimate if not available
                    'tax' => $order->tax ?? ($order->total_amount * 0.1), // Estimate if not available
                    'shipping' => $order->shipping ?? ($order->total_amount * 0.05), // Estimate if not available
                    'createdAt' => $order->created_at->toISOString(), // React expects 'createdAt'
                    'customerName' => $order->user ? $order->user->name : 'N/A', // React expects 'customerName'
                    'customerEmail' => $order->user ? $order->user->email : 'N/A', // React expects 'customerEmail'
                    'items' => $order->orderItems->map(function($item) {
                        $product = $item->product;
                        return [
                            'id' => $item->id,
                            'product_id' => $item->product_id,
                            'product_name' => $product ? $product->name : 'N/A',
                            'productName' => $product ? $product->name : 'N/A', // React fallback
                            'name' => $product ? $product->name : 'N/A', // React fallback
                            'productImage' => $product && $product->images ? 
                                (is_array($product->images) ? $product->images[0] : $product->images) : 
                                null,
                            'image' => $product && $product->images ? 
                                (is_array($product->images) ? $product->images[0] : $product->images) : 
                                null, // React fallback
                            'sku' => $product ? $product->sku : 'N/A',
                            'brand' => $product ? ($product->brand ?? 'Unknown Brand') : 'N/A',
                            'category' => $product && $product->category ? $product->category->name : 'N/A',
                            'description' => $product ? $product->short_description ?? $product->description : 'N/A',
                            'original_price' => $product ? $product->price : $item->price,
                            'sale_price' => $product ? $product->sale_price : null,
                            'stock_quantity' => $product ? $product->stock_quantity : 0,
                            'is_active' => $product ? $product->is_active : false,
                            'quantity' => $item->quantity,
                            'price' => $item->price, // Price at time of order
                            'subtotal' => $item->quantity * $item->price,
                            'total' => $item->quantity * $item->price, // React fallback
                        ];
                    }),
                    'shippingAddress' => $order->shipping_address,
                    'payment_method' => $order->payment_method,
                    'payment_status' => $order->payment_status,
                    'notes' => $order->notes,
                    'items_count' => $order->orderItems->sum('quantity'),
                    'can_be_cancelled' => $order->can_be_cancelled,
                    'user' => $order->user ? [
                        'id' => $order->user->id,
                        'name' => $order->user->name,
                        'email' => $order->user->email,
                    ] : null,
                ];
            });

            // Format response to match React admin service expectations
            return response()->json([
                'orders' => $transformedOrders,
                'total' => $orders->total(),
                'totalPages' => $orders->lastPage(),
                'currentPage' => $orders->currentPage(),
                'meta' => [
                    'current_page' => $orders->currentPage(),
                    'last_page' => $orders->lastPage(),
                    'per_page' => $orders->perPage(),
                    'total' => $orders->total(),
                ],
                'statistics' => $stats,
                'filters_applied' => [
                    'status' => $request->status,
                    'user_id' => $request->user_id,
                    'date_from' => $request->date_from,
                    'date_to' => $request->date_to,
                    'min_amount' => $request->min_amount,
                    'max_amount' => $request->max_amount,
                    'search' => $request->search,
                    'sort_by' => $sortBy,
                    'sort_direction' => $sortDirection,
                ]
            ], Response::HTTP_OK);

        } catch (\Exception $e) {
            return response()->json([
                'message' => 'Failed to fetch orders',
                'error' => 'Something went wrong while fetching orders'
            ], Response::HTTP_INTERNAL_SERVER_ERROR);
        }
    }


    /**
     * Calculate basic statistics for the index page
     */
    private function calculateStatistics($request)
    {
        $query = Order::query();

        // Apply same filters as main query
        if ($request->has('status')) {
            $query->status($request->status);
        }
        if ($request->has('user_id')) {
            $query->byUser($request->user_id);
        }
        if ($request->has('date_from')) {
            $query->where('created_at', '>=', Carbon::parse($request->date_from)->startOfDay());
        }
        if ($request->has('date_to')) {
            $query->where('created_at', '<=', Carbon::parse($request->date_to)->endOfDay());
        }

        return [
            'total_orders' => (clone $query)->count(),
            'total_revenue' => (clone $query)->whereNotIn('status', [Order::STATUS_CANCELLED])->sum('total_amount'),
            'pending_orders' => (clone $query)->status(Order::STATUS_PENDING)->count(),
            'processing_orders' => (clone $query)->status(Order::STATUS_PROCESSING)->count(),
            'shipped_orders' => (clone $query)->status(Order::STATUS_SHIPPED)->count(),
            'delivered_orders' => (clone $query)->status(Order::STATUS_DELIVERED)->count(),
            'cancelled_orders' => (clone $query)->status(Order::STATUS_CANCELLED)->count(),
        ];
    }

    /**
     * @OA\Patch(
     *     path="/api/admin/orders/{id}/status",
     *     summary="Update order status",
     *     description="Update the status of a specific order - Expected by React Admin Service",
     *     operationId="updateOrderStatus",
     *     tags={"Admin - Orders"},
     *     security={{"sanctum":{}}},
     *     @OA\Parameter(
     *         name="id",
     *         in="path",
     *         description="Order ID",
     *         required=true,
     *         @OA\Schema(type="integer", example=1)
     *     ),
     *     @OA\RequestBody(
     *         required=true,
     *         @OA\JsonContent(
     *             required={"status"},
     *             @OA\Property(property="status", type="string", enum={"pending", "processing", "shipped", "delivered", "cancelled"}, example="processing")
     *         )
     *     ),
     *     @OA\Response(
     *         response=200,
     *         description="Order status updated successfully",
     *         @OA\JsonContent(
     *             @OA\Property(property="id", type="integer", example=1),
     *             @OA\Property(property="status", type="string", example="processing"),
     *             @OA\Property(property="updated_at", type="string", format="date-time")
     *         )
     *     ),
     *     @OA\Response(response=401, description="Unauthenticated"),
     *     @OA\Response(response=403, description="Unauthorized - Admin access required"),
     *     @OA\Response(response=404, description="Order not found"),
     *     @OA\Response(response=422, description="Validation error")
     * )
     */
    public function updateStatus($id, Request $request)
    {
        $validator = Validator::make($request->all(), [
            'status' => ['required', 'in:pending,processing,shipped,delivered,cancelled'],
        ]);

        if ($validator->fails()) {
            return response()->json([
                'message' => 'Validation failed',
                'errors' => $validator->errors()
            ], Response::HTTP_UNPROCESSABLE_ENTITY);
        }

        try {
            $order = Order::findOrFail($id);
            $newStatus = $request->status;

            // Update order status
            $order->update(['status' => $newStatus]);

            // Return the updated order in the format expected by React admin service
            return response()->json([
                'id' => $order->id,
                'status' => $order->status,
                'updated_at' => $order->updated_at,
                'order_number' => $order->order_number,
                'user_id' => $order->user_id,
                'total' => $order->total_amount,
            ], Response::HTTP_OK);

        } catch (\Illuminate\Database\Eloquent\ModelNotFoundException $e) {
            return response()->json([
                'message' => 'Order not found'
            ], Response::HTTP_NOT_FOUND);
        } catch (\Exception $e) {
            return response()->json([
                'message' => 'Failed to update order status',
                'error' => 'Something went wrong while updating order status'
            ], Response::HTTP_INTERNAL_SERVER_ERROR);
        }
    }
}