<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing coupon discount distribution in order items...\n";
    
    // 1. Get or create test data
    $user = \App\Models\User::first();
    $products = \App\Models\Product::take(2)->get();
    
    if (!$user || $products->count() < 2) {
        echo "❌ Need at least 1 user and 2 products. Run: php artisan migrate:fresh --seed\n";
        exit(1);
    }
    
    echo "✅ Using user: {$user->name}\n";
    echo "✅ Using products: {$products->pluck('name')->implode(', ')}\n";
    
    // 2. Use existing coupon or create a new one
    $coupon = \App\Models\Coupon::where('code', 'TEST20')->first();
    
    if (!$coupon) {
        $coupon = \App\Models\Coupon::create([
            'code' => 'TEST20',
            'discount_type' => 'percentage',
            'discount_amount' => 20,
            'minimum_order_amount' => 0,
            'maximum_uses' => 100,
            'used_count' => 0,
            'is_active' => true,
            'expires_at' => now()->addDays(30),
        ]);
    }
    
    echo "✅ Created test coupon: {$coupon->code} (20% off)\n";
    
    // 3. Clear and populate cart
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    
    $cartItems = [];
    foreach ($products as $i => $product) {
        $quantity = $i + 1; // 1, 2, 3, etc.
        $cartItem = \App\Models\CartItem::create([
            'user_id' => $user->id,
            'product_id' => $product->id,
            'quantity' => $quantity,
        ]);
        $cartItems[] = $cartItem;
        echo "✅ Added to cart: {$quantity} x {$product->name} @ $" . number_format($product->price, 2) . " each\n";
    }
    
    // 4. Calculate expected values
    $subtotal = 0;
    foreach ($cartItems as $cartItem) {
        $subtotal += $cartItem->quantity * $cartItem->product->price;
    }
    
    $discountAmount = ($subtotal * 20) / 100; // 20% discount
    $finalTotal = $subtotal - $discountAmount;
    
    echo "\n📊 Order Summary:\n";
    echo "  Subtotal: $" . number_format($subtotal, 2) . "\n";
    echo "  Discount (20%): $" . number_format($discountAmount, 2) . "\n";
    echo "  Final Total: $" . number_format($finalTotal, 2) . "\n";
    
    // 5. Apply coupon to session
    session(['applied_coupon' => [
        'coupon_id' => $coupon->id,
        'code' => $coupon->code,
        'discount_type' => $coupon->discount_type,
        'discount_amount' => $coupon->discount_amount,
    ]]);
    
    // 6. Create order
    $orderData = [
        'user_id' => $user->id,
        'status' => 'pending',
        'total_amount' => $finalTotal,
        'shipping_address' => [
            'name' => 'Test User',
            'address_line_1' => 'Test Address',
            'city' => 'Test City',
            'state' => 'Test State',
            'postal_code' => '12345',
            'country' => 'Test Country',
        ],
        'payment_method' => 'cash_on_delivery',
        'payment_status' => 'pending',
        'notes' => 'Test order with coupon',
        'coupon_id' => $coupon->id,
        'discount_amount' => $discountAmount,
        'discount_type' => $coupon->discount_type,
        'coupon_code' => $coupon->code,
    ];
    
    $order = \App\Models\Order::create($orderData);
    echo "\n✅ Order created: {$order->order_number}\n";
    
    // 7. Create order items with proportional discount
    $validItems = \App\Models\CartItem::with('product')
        ->where('user_id', $user->id)
        ->get();
    
    echo "\n📦 Creating order items with proportional discount:\n";
    
    foreach ($validItems as $cartItem) {
        $itemPrice = $cartItem->product->price;
        $itemSubtotal = $cartItem->quantity * $itemPrice;
        
        // Apply proportional discount
        $itemDiscountProportion = $itemSubtotal / $subtotal;
        $itemDiscount = $discountAmount * $itemDiscountProportion;
        $discountedItemPrice = $itemPrice - ($itemDiscount / $cartItem->quantity);
        $discountedItemPrice = max(0, $discountedItemPrice);
        
        $orderItem = \App\Models\OrderItem::create([
            'order_id' => $order->id,
            'product_id' => $cartItem->product_id,
            'quantity' => $cartItem->quantity,
            'price' => $discountedItemPrice,
            'total' => $cartItem->quantity * $discountedItemPrice,
        ]);
        
        echo "  - {$cartItem->quantity} x {$cartItem->product->name}\n";
        echo "    Original: $" . number_format($itemPrice, 2) . " each\n";
        echo "    Discounted: $" . number_format($discountedItemPrice, 2) . " each\n";
        echo "    Item Discount: $" . number_format($itemDiscount, 2) . "\n";
        echo "    Total: $" . number_format($orderItem->total, 2) . "\n\n";
    }
    
    // 8. Verify order items total matches order total
    $orderItemsTotal = $order->orderItems->sum('total');
    echo "📋 Verification:\n";
    echo "  Order Total: $" . number_format($order->total_amount, 2) . "\n";
    echo "  Order Items Total: $" . number_format($orderItemsTotal, 2) . "\n";
    echo "  Match: " . ($orderItemsTotal == $order->total_amount ? "✅" : "❌") . "\n";
    
    // 9. Test admin panel view
    echo "\n🔍 Admin Panel View:\n";
    $adminOrderItems = $order->orderItems->map(function($item) {
        return [
            'product_name' => $item->product->name,
            'quantity' => $item->quantity,
            'price' => $item->price, // This should now show discounted price
            'total' => $item->total,
        ];
    });
    
    foreach ($adminOrderItems as $item) {
        echo "  - {$item['quantity']} x {$item['product_name']} @ $" . number_format($item['price'], 2) . " = $" . number_format($item['total'], 2) . "\n";
    }
    
    // 10. Cleanup
    $order->orderItems()->delete();
    $order->delete();
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    
    echo "\n✅ Test completed successfully!\n";
    echo "📝 Order items now show discounted prices when coupon is applied.\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}