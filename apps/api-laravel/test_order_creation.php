<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing order creation with exact data from logs...\n";
    
    // Simulate the data from the logs
    $orderData = [
        'user_id' => 1,
        'status' => 'pending',
        'total_amount' => 60.48,
        'shipping_address' => [
            'name' => 'Admin User',
            'address_line_1' => 'Lebanon',
            'city' => 'beirut',
            'state' => 'N/A',
            'postal_code' => '00000',
            'country' => 'Palestine',
            'phone' => '76681436'
        ],
        'payment_method' => 'cash_on_delivery',
        'payment_status' => 'pending',
        'notes' => null,
        'coupon_code' => 'HPKLRGJA',
        'discount_amount' => 14,
        'discount_type' => 'fixed',
    ];
    
    echo "Creating order with data:\n";
    echo json_encode($orderData, JSON_PRETTY_PRINT) . "\n";
    
    try {
        $order = \App\Models\Order::create($orderData);
        echo "✅ Order created successfully! ID: {$order->id}\n";
        echo "Order details:\n";
        echo "  - Payment Method: {$order->payment_method}\n";
        echo "  - Payment Status: {$order->payment_status}\n";
        echo "  - Coupon Code: {$order->coupon_code}\n";
        echo "  - Discount Amount: {$order->discount_amount}\n";
        
        // Clean up
        $order->delete();
        echo "✅ Test order cleaned up\n";
        
    } catch (Exception $e) {
        echo "❌ Order creation failed: " . $e->getMessage() . "\n";
        echo "Error Code: " . $e->getCode() . "\n";
        
        // Check if it's a constraint violation
        if (strpos($e->getMessage(), 'orders_payment_status_check') !== false) {
            echo "\n⚠️  This is the payment_status constraint violation!\n";
            echo "The issue is that payment_status is being set to an invalid value.\n";
            echo "Valid values are: pending, completed, failed, refunded\n";
        }
    }
    
} catch (Exception $e) {
    echo "❌ Bootstrap Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}