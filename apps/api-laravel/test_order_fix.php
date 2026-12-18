<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing order creation fix...\n";
    
    // 1. Setup test data
    $user = \App\Models\User::first();
    $product = \App\Models\Product::first();
    
    if (!$user || !$product) {
        echo "❌ Need at least 1 user and 1 product\n";
        exit(1);
    }
    
    echo "✅ Using user: {$user->name}\n";
    echo "✅ Using product: {$product->name}\n";
    
    // 2. Setup cart
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    
    $cartItem = \App\Models\CartItem::create([
        'user_id' => $user->id,
        'product_id' => $product->id,
        'quantity' => 1,
    ]);
    
    echo "✅ Added 1 x {$product->name} to cart\n";
    
    // 3. Create order data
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
        'notes' => 'Test order'
    ];
    
    // 4. Create a mock request
    $request = new \Illuminate\Http\Request();
    $request->replace($orderData);
    
    // Mock the user authentication
    $request->setUserResolver(function() use ($user) {
        return $user;
    });
    
    // 5. Try to create order using the controller
    try {
        $couponService = $app->make(\App\Services\CouponService::class);
        $controller = new \App\Http\Controllers\Api\OrderController($couponService);
        
        // Start output buffering to capture any output
        ob_start();
        $response = $controller->store($request);
        $output = ob_get_clean();
        
        $statusCode = $response->getStatusCode();
        $responseData = json_decode($response->getContent(), true);
        
        echo "🚀 Order creation attempt:\n";
        echo "  Status Code: {$statusCode}\n";
        
        if ($statusCode == 201) {
            echo "✅ Order created successfully!\n";
            echo "  Order ID: {$responseData['order']['id']}\n";
            echo "  Order Number: {$responseData['order']['order_number']}\n";
            echo "  Total: $" . number_format($responseData['order']['total_amount'], 2) . "\n";
            
            // Check if order items were created correctly
            $order = \App\Models\Order::find($responseData['order']['id']);
            $orderItems = $order->orderItems;
            
            echo "  Order Items: {$orderItems->count()}\n";
            foreach ($orderItems as $item) {
                echo "    - {$item->quantity} x {$item->product->name} @ $" . number_format($item->price, 2) . "\n";
            }
            
        } else {
            echo "❌ Order creation failed!\n";
            echo "  Response: " . json_encode($responseData, JSON_PRETTY_PRINT) . "\n";
        }
        
        if ($output) {
            echo "  Output: {$output}\n";
        }
        
    } catch (Exception $e) {
        echo "❌ Controller Error: " . $e->getMessage() . "\n";
        echo "  File: " . $e->getFile() . ":" . $e->getLine() . "\n";
    }
    
    // 6. Clean up
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    
} catch (Exception $e) {
    echo "❌ Bootstrap Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}