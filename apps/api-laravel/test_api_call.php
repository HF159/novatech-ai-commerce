<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing order creation via HTTP API...\n";
    
    // 1. Get user and product
    $user = \App\Models\User::first();
    $product = \App\Models\Product::first();
    
    if (!$user || !$product) {
        echo "❌ Need user and product data\n";
        exit(1);
    }
    
    // 2. Create auth token
    $token = $user->createToken('test-token')->plainTextToken;
    echo "✅ Created auth token for user: {$user->name}\n";
    
    // 3. Add item to cart
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    $cartItem = \App\Models\CartItem::create([
        'user_id' => $user->id,
        'product_id' => $product->id,
        'quantity' => 1,
    ]);
    echo "✅ Added 1 x {$product->name} to cart\n";
    
    // 4. Prepare order data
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
    
    // 5. Make HTTP request
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, 'http://localhost:8000/api/orders');
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($orderData));
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        'Content-Type: application/json',
        'Accept: application/json',
        'Authorization: Bearer ' . $token,
    ]);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 30);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    echo "🚀 API Request Result:\n";
    echo "  HTTP Status: {$httpCode}\n";
    
    if ($response === false) {
        echo "❌ CURL Error: " . curl_error($ch) . "\n";
    } else {
        $responseData = json_decode($response, true);
        
        if ($httpCode == 201) {
            echo "✅ Order created successfully!\n";
            echo "  Order Number: {$responseData['order']['order_number']}\n";
            echo "  Total: $" . number_format($responseData['order']['total_amount'], 2) . "\n";
            
            // Check order items
            $order = \App\Models\Order::find($responseData['order']['id']);
            $orderItems = $order->orderItems;
            
            echo "  Order Items:\n";
            foreach ($orderItems as $item) {
                echo "    - {$item->quantity} x {$item->product->name} @ $" . number_format($item->price, 2) . "\n";
            }
            
        } else {
            echo "❌ Order creation failed!\n";
            echo "  Response: " . json_encode($responseData, JSON_PRETTY_PRINT) . "\n";
        }
    }
    
    // 6. Clean up
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    $user->tokens()->delete();
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}