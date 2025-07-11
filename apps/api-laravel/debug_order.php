<?php

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';

use App\Models\User;
use App\Models\Product;
use App\Models\CartItem;
use App\Models\Order;
use App\Models\OrderItem;
use Illuminate\Support\Facades\DB;

try {
    echo "🔍 Testing order creation process...\n";
    
    // Get a test user
    $user = User::where('role', 'user')->first();
    if (!$user) {
        echo "❌ No user found\n";
        exit;
    }
    echo "✅ User found: {$user->name} (ID: {$user->id})\n";
    
    // Get a test product
    $product = Product::where('is_active', true)->first();
    if (!$product) {
        echo "❌ No active product found\n";
        exit;
    }
    echo "✅ Product found: {$product->name} (ID: {$product->id})\n";
    
    // Create a test cart item
    $cartItem = CartItem::create([
        'user_id' => $user->id,
        'product_id' => $product->id,
        'quantity' => 1,
    ]);
    echo "✅ Cart item created: {$cartItem->id}\n";
    
    // Test cart item retrieval
    $cartItems = CartItem::with(['product'])
                        ->forUser($user->id)
                        ->withActiveProducts()
                        ->get();
    
    echo "✅ Cart items retrieved: " . $cartItems->count() . "\n";
    
    if ($cartItems->isEmpty()) {
        echo "❌ No cart items found\n";
        exit;
    }
    
    // Calculate total
    $totalAmount = 0;
    foreach ($cartItems as $item) {
        $price = $item->product->effective_price;
        $total = $item->quantity * $price;
        $totalAmount += $total;
        echo "✅ Item: {$item->product->name} x{$item->quantity} = ${$total}\n";
    }
    
    echo "✅ Total amount: ${$totalAmount}\n";
    
    // Test order creation
    $order = Order::create([
        'user_id' => $user->id,
        'status' => Order::STATUS_PENDING,
        'total_amount' => $totalAmount,
        'shipping_address' => [
            'name' => $user->name,
            'address_line_1' => '123 Test Street',
            'city' => 'Test City',
            'state' => 'Test State',
            'postal_code' => '12345',
            'country' => 'USA',
            'phone' => $user->phone ?? '+1-555-0000',
        ],
        'payment_method' => 'cash_on_delivery',
        'payment_status' => 'pending',
        'notes' => 'Test order',
    ]);
    
    echo "✅ Order created: {$order->id} - {$order->order_number}\n";
    
    // Create order items
    foreach ($cartItems as $cartItem) {
        $orderItem = OrderItem::create([
            'order_id' => $order->id,
            'product_id' => $cartItem->product_id,
            'quantity' => $cartItem->quantity,
            'price' => $cartItem->product->effective_price,
            'total' => $cartItem->quantity * $cartItem->product->effective_price,
        ]);
        
        echo "✅ Order item created: {$orderItem->id}\n";
    }
    
    // Clean up
    $cartItem->delete();
    $order->orderItems()->delete();
    $order->delete();
    
    echo "✅ Test completed successfully!\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace: " . $e->getTraceAsString() . "\n";
}