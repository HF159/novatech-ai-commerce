<?php

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Http\Kernel::class);

echo "🔍 Debugging Order Visibility Issue\n\n";

// Check if orders exist at all
$totalOrders = App\Models\Order::count();
echo "📊 Total Orders in Database: $totalOrders\n";

if ($totalOrders > 0) {
    // Get latest orders
    $latestOrders = App\Models\Order::with(['user', 'orderItems.product'])
                                   ->orderBy('created_at', 'desc')
                                   ->take(5)
                                   ->get();
    
    echo "📋 Latest 5 Orders:\n";
    foreach ($latestOrders as $order) {
        echo "- Order #" . $order->id . " (" . $order->order_number . ")\n";
        echo "  User: " . ($order->user ? $order->user->name . " (" . $order->user->email . ")" : 'No user') . "\n";
        echo "  Status: " . $order->status . "\n";
        echo "  Total: $" . number_format($order->total_amount, 2) . "\n";
        echo "  Items: " . $order->orderItems->count() . "\n";
        echo "  Created: " . $order->created_at . "\n";
        echo "  ---\n";
    }
    
    // Check if admin user exists
    $admin = App\Models\User::where('role', 'admin')->first();
    if ($admin) {
        echo "\n✅ Admin user found: " . $admin->email . "\n";
    } else {
        echo "\n❌ No admin user found!\n";
    }
    
    // Test the admin orders query directly
    echo "\n🔍 Testing Admin Orders Query:\n";
    $adminOrders = App\Models\Order::with(['user', 'orderItems.product'])
                                  ->withCount('orderItems')
                                  ->orderBy('created_at', 'desc')
                                  ->get();
    
    echo "📊 Admin Orders Query Result: " . $adminOrders->count() . " orders\n";
    
    if ($adminOrders->count() > 0) {
        $firstOrder = $adminOrders->first();
        echo "📋 First Order Data:\n";
        echo "- ID: " . $firstOrder->id . "\n";
        echo "- Order Number: " . $firstOrder->order_number . "\n";
        echo "- User: " . ($firstOrder->user ? $firstOrder->user->name : 'No user') . "\n";
        echo "- Status: " . $firstOrder->status . "\n";
        echo "- Total: $" . number_format($firstOrder->total_amount, 2) . "\n";
        echo "- Items Count: " . $firstOrder->order_items_count . "\n";
        echo "- Created: " . $firstOrder->created_at . "\n";
        
        // Check order items
        echo "- Order Items:\n";
        foreach ($firstOrder->orderItems as $item) {
            echo "  * " . ($item->product ? $item->product->name : 'Unknown Product') . " (Qty: " . $item->quantity . ", Price: $" . number_format($item->price, 2) . ")\n";
        }
    }
    
} else {
    echo "\n❌ No orders found in database.\n";
    echo "💡 To create test orders, run: php artisan db:seed\n";
    
    // Check if users exist
    $totalUsers = App\Models\User::count();
    echo "👥 Total Users in Database: $totalUsers\n";
    
    if ($totalUsers > 0) {
        $users = App\Models\User::take(3)->get();
        echo "👤 Sample Users:\n";
        foreach ($users as $user) {
            echo "- " . $user->name . " (" . $user->email . ") - Role: " . $user->role . "\n";
        }
    } else {
        echo "❌ No users found in database. Please run: php artisan db:seed\n";
    }
}

// Check if the issue is with real-time order creation
echo "\n🎯 Checking Recent Order Creation:\n";
$recentOrders = App\Models\Order::where('created_at', '>=', now()->subHour())
                               ->with(['user', 'orderItems.product'])
                               ->orderBy('created_at', 'desc')
                               ->get();

if ($recentOrders->count() > 0) {
    echo "✅ Found " . $recentOrders->count() . " recent orders (last hour)\n";
    foreach ($recentOrders as $order) {
        echo "- Order #" . $order->id . " created at " . $order->created_at . "\n";
    }
} else {
    echo "❌ No recent orders found (last hour)\n";
    echo "💡 Try placing a new order to test real-time visibility\n";
}