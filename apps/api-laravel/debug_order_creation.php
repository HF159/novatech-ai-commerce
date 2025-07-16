<?php
// Debug script to test order creation
// Run this with: php debug_order_creation.php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\\Contracts\\Http\\Kernel');
    $kernel->bootstrap();
    
    echo "Testing order creation...\n";
    
    // Test 1: Check if migration ran
    $hasDiscountAmount = Schema::hasColumn('orders', 'discount_amount');
    $hasDiscountType = Schema::hasColumn('orders', 'discount_type');
    $hasCouponCode = Schema::hasColumn('orders', 'coupon_code');
    
    echo "Checking orders table columns:\n";
    echo "  - discount_amount: " . ($hasDiscountAmount ? "✅" : "❌") . "\n";
    echo "  - discount_type: " . ($hasDiscountType ? "✅" : "❌") . "\n";
    echo "  - coupon_code: " . ($hasCouponCode ? "✅" : "❌") . "\n";
    
    if (!$hasDiscountAmount || !$hasDiscountType || !$hasCouponCode) {
        echo "\n⚠️  Running migration...\n";
        $exitCode = Artisan::call('migrate');
        echo "Migration exit code: $exitCode\n";
        
        // Check again
        $hasDiscountAmount = Schema::hasColumn('orders', 'discount_amount');
        $hasDiscountType = Schema::hasColumn('orders', 'discount_type');
        $hasCouponCode = Schema::hasColumn('orders', 'coupon_code');
        
        echo "After migration:\n";
        echo "  - discount_amount: " . ($hasDiscountAmount ? "✅" : "❌") . "\n";
        echo "  - discount_type: " . ($hasDiscountType ? "✅" : "❌") . "\n";
        echo "  - coupon_code: " . ($hasCouponCode ? "✅" : "❌") . "\n";
    }
    
    // Test 2: Check if we can get cart items
    $user = \App\Models\User::first();
    if ($user) {
        echo "\nTesting with user: {$user->name} (ID: {$user->id})\n";
        
        $cartItems = \App\Models\CartItem::where('user_id', $user->id)
            ->with('product')
            ->get();
        
        echo "Cart items count: " . $cartItems->count() . "\n";
        
        if ($cartItems->count() > 0) {
            $subtotal = $cartItems->sum(function($item) {
                return $item->product->price * $item->quantity;
            });
            echo "Cart subtotal: $" . number_format($subtotal, 2) . "\n";
        }
    }
    
    // Test 3: Check if Order model works
    echo "\nTesting Order model...\n";
    $orderData = [
        'user_id' => 1,
        'status' => 'pending',
        'total_amount' => 100.00,
        'shipping_address' => [
            'name' => 'Test User',
            'address_line_1' => 'Test Address',
            'city' => 'Test City',
            'state' => 'Test State',
            'postal_code' => '12345',
            'country' => 'Test Country'
        ],
        'payment_method' => 'cash_on_delivery',
        'payment_status' => 'pending',
        'notes' => 'Test order'
    ];
    
    // Test creating order without coupon fields first
    echo "Testing order creation without coupon fields...\n";
    try {
        $order = \App\Models\Order::create($orderData);
        echo "✅ Order created successfully! ID: {$order->id}\n";
        
        // Clean up
        $order->delete();
        echo "✅ Test order cleaned up\n";
    } catch (Exception $e) {
        echo "❌ Order creation failed: " . $e->getMessage() . "\n";
    }
    
    // Test with coupon fields
    if ($hasDiscountAmount && $hasDiscountType && $hasCouponCode) {
        echo "\nTesting order creation with coupon fields...\n";
        $orderDataWithCoupon = $orderData;
        $orderDataWithCoupon['discount_amount'] = 10.00;
        $orderDataWithCoupon['discount_type'] = 'fixed';
        $orderDataWithCoupon['coupon_code'] = 'TEST10';
        
        try {
            $order = \App\Models\Order::create($orderDataWithCoupon);
            echo "✅ Order with coupon created successfully! ID: {$order->id}\n";
            
            // Clean up
            $order->delete();
            echo "✅ Test order with coupon cleaned up\n";
        } catch (Exception $e) {
            echo "❌ Order with coupon creation failed: " . $e->getMessage() . "\n";
        }
    }
    
    echo "\n🎉 Debug complete!\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}