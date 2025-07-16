<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing order creation with coupon via HTTP API...\n";
    
    // 1. Get user and products
    $user = \App\Models\User::first();
    $products = \App\Models\Product::take(2)->get();
    
    if (!$user || $products->count() < 2) {
        echo "❌ Need user and at least 2 products\n";
        exit(1);
    }
    
    // 2. Create auth token
    $token = $user->createToken('test-token')->plainTextToken;
    echo "✅ Created auth token for user: {$user->name}\n";
    
    // 3. Add items to cart
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    $totalOriginal = 0;
    
    foreach ($products as $i => $product) {
        $quantity = $i + 1;
        $cartItem = \App\Models\CartItem::create([
            'user_id' => $user->id,
            'product_id' => $product->id,
            'quantity' => $quantity,
        ]);
        $totalOriginal += $quantity * $product->price;
        echo "✅ Added {$quantity} x {$product->name} @ $" . number_format($product->price, 2) . "\n";
    }
    
    echo "Total before discount: $" . number_format($totalOriginal, 2) . "\n";
    
    // 4. Create and apply coupon
    $coupon = \App\Models\Coupon::create([
        'code' => 'APITEST20',
        'discount_type' => 'percentage',
        'discount_amount' => 20,
        'minimum_order_amount' => 0,
        'usage_limit' => 10,
        'used_count' => 0,
        'is_active' => true,
        'expires_at' => now()->addDays(1),
    ]);
    
    echo "✅ Created coupon: {$coupon->code} (20% off)\n";
    
    // 5. Apply coupon via API
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, 'http://localhost:8000/api/coupons/apply');
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode(['code' => $coupon->code]));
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
    
    if ($httpCode == 200) {
        echo "✅ Coupon applied successfully\n";
    } else {
        echo "❌ Failed to apply coupon (HTTP {$httpCode})\n";
        echo "Response: {$response}\n";
    }
    
    // 6. Create order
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
        'notes' => 'Test order with coupon via API'
    ];
    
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
    
    echo "\n🚀 Order Creation Result:\n";
    echo "  HTTP Status: {$httpCode}\n";
    
    if ($response === false) {
        echo "❌ CURL Error: " . curl_error($ch) . "\n";
    } else {
        $responseData = json_decode($response, true);
        
        if ($httpCode == 201) {
            echo "✅ Order created successfully!\n";
            echo "  Order Number: {$responseData['order']['order_number']}\n";
            echo "  Total: $" . number_format($responseData['order']['total_amount'], 2) . "\n";
            
            // Check order items and discount
            $order = \App\Models\Order::find($responseData['order']['id']);
            
            echo "  Coupon Applied: {$order->coupon_code}\n";
            echo "  Discount Amount: $" . number_format($order->discount_amount, 2) . "\n";
            echo "  Discount Type: {$order->discount_type}\n";
            
            $orderItems = $order->orderItems;
            echo "  Order Items (with proportional discount):\n";
            
            $totalFromItems = 0;
            foreach ($orderItems as $item) {
                $totalFromItems += $item->total;
                echo "    - {$item->quantity} x {$item->product->name} @ $" . number_format($item->price, 2) . " = $" . number_format($item->total, 2) . "\n";
            }
            
            echo "  Verification:\n";
            echo "    Order Total: $" . number_format($order->total_amount, 2) . "\n";
            echo "    Items Total: $" . number_format($totalFromItems, 2) . "\n";
            echo "    Match: " . ($totalFromItems == $order->total_amount ? "✅" : "❌") . "\n";
            
            $expectedDiscount = ($totalOriginal * 20) / 100;
            $expectedTotal = $totalOriginal - $expectedDiscount;
            echo "    Expected Total: $" . number_format($expectedTotal, 2) . "\n";
            echo "    Calculation Check: " . (abs($expectedTotal - $order->total_amount) < 0.01 ? "✅" : "❌") . "\n";
            
        } else {
            echo "❌ Order creation failed!\n";
            echo "  Response: " . json_encode($responseData, JSON_PRETTY_PRINT) . "\n";
        }
    }
    
    // 7. Clean up
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    $user->tokens()->delete();
    $coupon->delete();
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}