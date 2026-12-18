<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Debugging request data processing...\n";
    
    // Simulate the exact request data from the logs
    $requestData = [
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
        'notes' => 'ii'
    ];
    
    echo "Request data:\n";
    echo json_encode($requestData, JSON_PRETTY_PRINT) . "\n";
    
    // Simulate the exact order creation array from the controller
    $orderData = [
        'user_id' => 1,
        'status' => 'pending',
        'total_amount' => 2299.99,
        'shipping_address' => $requestData['shipping_address'],
        'payment_method' => 'cash_on_delivery',
        'payment_status' => 'pending',
        'notes' => $requestData['notes'],
        'coupon_id' => null,
        'discount_amount' => 0,
        'discount_type' => null,
        'coupon_code' => null,
    ];
    
    echo "\nOrder data array:\n";
    echo json_encode($orderData, JSON_PRETTY_PRINT) . "\n";
    
    // Check if there's any issue with the array
    echo "\nChecking specific values:\n";
    echo "payment_method: " . $orderData['payment_method'] . "\n";
    echo "payment_status: " . $orderData['payment_status'] . "\n";
    
    // Try to create the order
    echo "\nTrying to create order...\n";
    try {
        $order = \App\Models\Order::create($orderData);
        echo "✅ Order created successfully! ID: {$order->id}\n";
        echo "  - payment_method: " . $order->payment_method . "\n";
        echo "  - payment_status: " . $order->payment_status . "\n";
        
        // Clean up
        $order->delete();
        echo "✅ Test order cleaned up\n";
        
    } catch (Exception $e) {
        echo "❌ Order creation failed: " . $e->getMessage() . "\n";
        
        // Check if it's the specific constraint error
        if (strpos($e->getMessage(), 'orders_payment_status_check') !== false) {
            echo "\n⚠️  This is the payment_status constraint violation!\n";
            echo "The database received payment_status as: " . json_encode($orderData['payment_status']) . "\n";
            echo "But the constraint expects: pending, completed, failed, refunded\n";
        }
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}