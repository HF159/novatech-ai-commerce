<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing complete order API flow...\n";
    
    // 1. Create a user and get auth token
    $user = \App\Models\User::first();
    if (!$user) {
        echo "❌ No user found. Please run: php artisan migrate:fresh --seed\n";
        exit(1);
    }
    
    echo "✅ Using user: {$user->name} (ID: {$user->id})\n";
    
    // 2. Create a product if needed
    $product = \App\Models\Product::first();
    if (!$product) {
        echo "❌ No product found. Please run: php artisan migrate:fresh --seed\n";
        exit(1);
    }
    
    echo "✅ Using product: {$product->name} (ID: {$product->id})\n";
    
    // 3. Add item to cart
    $cartItem = \App\Models\CartItem::updateOrCreate(
        [
            'user_id' => $user->id,
            'product_id' => $product->id
        ],
        [
            'quantity' => 2
        ]
    );
    
    echo "✅ Cart item added: {$cartItem->quantity} x {$product->name}\n";
    
    // 4. Test order creation via API
    echo "\n🚀 Testing API order creation...\n";
    
    $orderData = [
        'shipping_address' => [
            'name' => 'Test User',
            'address_line_1' => 'Test Address 123',
            'city' => 'Test City',
            'state' => 'Test State',
            'postal_code' => '12345',
            'country' => 'Test Country',
            'phone' => '1234567890'
        ],
        'payment_method' => 'cash_on_delivery',
        'notes' => 'Test order via API'
    ];
    
    // Create a mock request
    $request = new \Illuminate\Http\Request();
    $request->replace($orderData);
    
    // Mock the user authentication
    $request->setUserResolver(function() use ($user) {
        return $user;
    });
    
    // Call the OrderController directly with dependencies
    $couponService = $app->make(\App\Services\CouponService::class);
    $controller = new \App\Http\Controllers\Api\OrderController($couponService);
    $response = $controller->store($request);
    
    $statusCode = $response->getStatusCode();
    $responseData = json_decode($response->getContent(), true);
    
    echo "Response Status: {$statusCode}\n";
    echo "Response Data: " . json_encode($responseData, JSON_PRETTY_PRINT) . "\n";
    
    if ($statusCode == 201) {
        echo "✅ Order created successfully!\n";
        $orderId = $responseData['order']['id'];
        
        // Verify order in database
        $order = \App\Models\Order::find($orderId);
        if ($order) {
            echo "✅ Order verified in database:\n";
            echo "  - ID: {$order->id}\n";
            echo "  - Status: {$order->status}\n";
            echo "  - Payment Method: {$order->payment_method}\n";
            echo "  - Payment Status: {$order->payment_status}\n";
            echo "  - Total: {$order->total_amount}\n";
            echo "  - Coupon Code: " . ($order->coupon_code ?? 'None') . "\n";
            echo "  - Discount: " . ($order->discount_amount ?? '0') . "\n";
        }
    } else {
        echo "❌ Order creation failed!\n";
        if (isset($responseData['errors'])) {
            echo "Errors: " . json_encode($responseData['errors'], JSON_PRETTY_PRINT) . "\n";
        }
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}