<?php

namespace App\Http\Controllers\Api\Admin;

use App\Http\Controllers\Controller;
use App\Models\Product;
use App\Models\Order;
use App\Models\User;
use App\Models\OrderItem;
use Carbon\Carbon;
use Illuminate\Http\Request;

class AdminDashboardController extends Controller
{
    public function stats()
    {
        $thisMonth = Carbon::now()->startOfMonth();
        $lastMonth = Carbon::now()->subMonth()->startOfMonth();
        $lastMonthEnd = Carbon::now()->subMonth()->endOfMonth();

        // Revenue calculations
        $thisMonthRevenue = Order::where('created_at', '>=', $thisMonth)
            ->where('status', 'delivered')
            ->sum('total_amount');
        
        $lastMonthRevenue = Order::whereBetween('created_at', [$lastMonth, $lastMonthEnd])
            ->where('status', 'delivered')
            ->sum('total_amount');

        $revenueChange = $lastMonthRevenue > 0 ? 
            (($thisMonthRevenue - $lastMonthRevenue) / $lastMonthRevenue) * 100 : 0;

        // Orders calculations
        $thisMonthOrders = Order::where('created_at', '>=', $thisMonth)->count();
        $lastMonthOrders = Order::whereBetween('created_at', [$lastMonth, $lastMonthEnd])->count();
        $ordersChange = $lastMonthOrders > 0 ? 
            (($thisMonthOrders - $lastMonthOrders) / $lastMonthOrders) * 100 : 0;

        // Customers calculations
        $totalCustomers = User::where('role', 'user')->count();
        $newCustomers = User::where('role', 'user')
            ->where('created_at', '>=', $thisMonth)
            ->count();
        $lastMonthCustomers = User::where('role', 'user')
            ->whereBetween('created_at', [$lastMonth, $lastMonthEnd])
            ->count();
        $customersChange = $lastMonthCustomers > 0 ? 
            (($newCustomers - $lastMonthCustomers) / $lastMonthCustomers) * 100 : 0;

        // Products calculations
        $totalProducts = Product::count();
        $lowStockProducts = Product::where('stock_quantity', '<', 10)->count();
        $outOfStockProducts = Product::where('stock_quantity', 0)->count();

        // Recent orders
        $recentOrders = Order::with(['user'])
            ->latest()
            ->limit(5)
            ->get()
            ->map(function ($order) {
                $customerName = 'Unknown';
                if ($order->user) {
                    if ($order->user->firstName && $order->user->lastName) {
                        $customerName = $order->user->firstName . ' ' . $order->user->lastName;
                    } else {
                        $customerName = $order->user->name ?? 'Unknown';
                    }
                }
                
                return [
                    'id' => $order->id,
                    'userId' => $order->user_id,
                    'customerName' => $customerName,
                    'total' => $order->total_amount,
                    'status' => $order->status,
                    'createdAt' => $order->created_at->toISOString(),
                ];
            });

        // Top products - based on order items
        $topProducts = Product::join('order_items', 'products.id', '=', 'order_items.product_id')
            ->join('orders', 'order_items.order_id', '=', 'orders.id')
            ->where('orders.status', 'delivered')
            ->selectRaw('products.id, products.name, 
                        SUM(order_items.quantity) as total_quantity, 
                        SUM(order_items.price * order_items.quantity) as total_revenue')
            ->groupBy('products.id', 'products.name')
            ->orderBy('total_quantity', 'desc')
            ->limit(5)
            ->get()
            ->map(function ($product) {
                return [
                    'id' => $product->id,
                    'name' => $product->name,
                    'sales' => $product->total_quantity,
                    'revenue' => $product->total_revenue,
                ];
            });

        // Today's revenue
        $todayRevenue = Order::whereDate('created_at', Carbon::today())
            ->where('status', 'delivered')
            ->sum('total_amount');

        // Revenue graph - last 7 days
        $revenueGraph = [];
        for ($i = 6; $i >= 0; $i--) {
            $date = Carbon::now()->subDays($i);
            $dayRevenue = Order::whereDate('created_at', $date)
                ->where('status', 'delivered')
                ->sum('total_amount');
            
            $revenueGraph[] = [
                'day' => $date->format('D'),
                'date' => $date->toDateString(),
                'amount' => round($dayRevenue, 2),
                'percentage' => 0 // Will be calculated on frontend based on max value
            ];
        }

        // Active users (users who logged in today - approximated by recent orders)
        $activeUsers = Order::whereDate('created_at', Carbon::today())
            ->distinct('user_id')
            ->count('user_id');

        // System uptime (99.9% hardcoded for now, can be replaced with real monitoring)
        $uptime = 99.9;

        return response()->json([
            'revenue' => [
                'thisMonth' => round($thisMonthRevenue, 2),
                'lastMonth' => round($lastMonthRevenue, 2),
                'change' => round($revenueChange, 1),
                'today' => round($todayRevenue, 2),
            ],
            'orders' => [
                'thisMonth' => $thisMonthOrders,
                'lastMonth' => $lastMonthOrders,
                'change' => round($ordersChange, 1),
            ],
            'customers' => [
                'total' => $totalCustomers,
                'new' => $newCustomers,
                'change' => round($customersChange, 1),
            ],
            'products' => [
                'total' => $totalProducts,
                'lowStock' => $lowStockProducts,
                'outOfStock' => $outOfStockProducts,
            ],
            'recentOrders' => $recentOrders,
            'topProducts' => $topProducts,
            'revenueGraph' => $revenueGraph,
            'activeUsers' => $activeUsers,
            'uptime' => $uptime,
        ]);
    }

}