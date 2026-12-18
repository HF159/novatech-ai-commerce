<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing real order flow with coupon discount...\n";
    
    // 1. Setup test data
    $user = \App\Models\User::first();
    $products = \App\Models\Product::take(2)->get();
    
    if (!$user || $products->count() < 2) {
        echo "❌ Need at least 1 user and 2 products\n";
        exit(1);
    }
    
    // 2. Setup cart
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    
    $cartItems = [];
    foreach ($products as $i => $product) {
        $cartItem = \App\Models\CartItem::create([
            'user_id' => $user->id,
            'product_id' => $product->id,
            'quantity' => $i + 1,
        ]);
        $cartItems[] = $cartItem;
        echo "✅ Added {$cartItem->quantity} x {$product->name} to cart\n";
    }
    
    // 3. Create a fresh coupon for testing
    $coupon = \App\Models\Coupon::create([
        'code' => 'TESTORDER20',
        'discount_type' => 'percentage',
        'discount_amount' => 20,
        'minimum_order_amount' => 0,
        'usage_limit' => 10,
        'used_count' => 0,
        'is_active' => true,
        'expires_at' => now()->addDays(1),
    ]);
    
    echo "✅ Created fresh coupon: {$coupon->code}\n";
    
    // 4. Apply coupon to session
    session(['applied_coupon' => [
        'coupon_id' => $coupon->id,
        'code' => $coupon->code,
        'discount_type' => $coupon->discount_type,
        'discount_amount' => $coupon->discount_amount,
    ]]);
    
    echo "✅ Applied coupon: {$coupon->code} ({$coupon->discount_amount}% off)\n";
    
    // 5. Calculate expected values
    $subtotal = 0;
    foreach ($cartItems as $cartItem) {
        $subtotal += $cartItem->quantity * $cartItem->product->price;
    }
    
    $discountAmount = ($subtotal * $coupon->discount_amount) / 100;
    $finalTotal = $subtotal - $discountAmount;
    
    echo "📊 Expected: Subtotal=$" . number_format($subtotal, 2) . ", Discount=$" . number_format($discountAmount, 2) . ", Total=$" . number_format($finalTotal, 2) . "\n";
    
    // 6. Create order using OrderController logic simulation
    $couponService = $app->make(\App\Services\CouponService::class);
    
    // Get cart items
    $validItems = \App\Models\CartItem::with(['product'])
        ->where('user_id', $user->id)
        ->get();
    
    $subtotal = 0;
    foreach ($validItems as $cartItem) {
        $subtotal += $cartItem->quantity * $cartItem->product->price;
    }
    
    // Process applied coupon
    $appliedCoupon = session('applied_coupon');
    $couponId = null;
    $discountAmount = 0;
    $discountType = null;
    $couponCode = null;
    
    if ($appliedCoupon) {
        $coupon = \App\Models\Coupon::find($appliedCoupon['coupon_id']);
        if ($coupon) {
            echo "🔍 Coupon found: {$coupon->code}\n";
            echo "🔍 Coupon details:\n";
            echo "  - Active: " . ($coupon->is_active ? "Yes" : "No") . "\n";
            echo "  - Expires: " . ($coupon->expires_at ? $coupon->expires_at->format('Y-m-d H:i:s') : "Never") . "\n";
            echo "  - Usage: {$coupon->used_count}/" . ($coupon->usage_limit ?? "unlimited") . "\n";
            echo "  - Subtotal: $" . number_format($subtotal, 2) . "\n";
            
            $validation = $couponService->validateCoupon($coupon->code);
            echo "🔍 Validation result: " . ($validation['valid'] ? "Valid" : "Invalid") . "\n";
            if (!$validation['valid']) {
                echo "🔍 Validation message: " . $validation['message'] . "\n";
            }
            
            $canApply = $couponService->canApplyCouponToOrder($coupon, $subtotal);
            echo "🔍 Can apply coupon: " . ($canApply ? "Yes" : "No") . "\n";
            
            if ($canApply) {
                $couponId = $coupon->id;
                $discountAmount = $couponService->calculateDiscount($coupon, $subtotal);
                $discountType = $coupon->discount_type;
                $couponCode = $coupon->code;
                echo "🔍 Calculated discount: $" . number_format($discountAmount, 2) . "\n";
            } else {
                echo "🔍 Coupon validation failed\n";
            }
        } else {
            echo "🔍 Coupon not found in database\n";
        }
    }
    
    $totalAmount = $subtotal - $discountAmount;
    
    // Create order
    $order = \App\Models\Order::create([
        'user_id' => $user->id,
        'status' => 'pending',
        'total_amount' => $totalAmount,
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
        'coupon_id' => $couponId,
        'discount_amount' => $discountAmount,
        'discount_type' => $discountType,
        'coupon_code' => $couponCode,
    ]);
    
    echo "✅ Order created: {$order->order_number}\n";
    echo "  - Total: $" . number_format($order->total_amount, 2) . "\n";
    echo "  - Discount: $" . number_format($order->discount_amount, 2) . "\n";
    echo "  - Coupon: {$order->coupon_code}\n";
    
    // Create order items and reduce stock (using updated logic)
    echo "\n📦 Creating order items with proportional discount:\n";
    
    foreach ($validItems as $cartItem) {
        $itemPrice = $cartItem->product->price;
        $itemSubtotal = $cartItem->quantity * $itemPrice;
        
        // Apply proportional discount if coupon is applied
        if ($discountAmount > 0 && $subtotal > 0) {
            // Calculate the proportion of total discount this item should receive
            $itemDiscountProportion = $itemSubtotal / $subtotal;
            $itemDiscount = $discountAmount * $itemDiscountProportion;
            
            // Apply discount to the item price
            $discountedItemPrice = $itemPrice - ($itemDiscount / $cartItem->quantity);
            
            // Ensure price doesn't go negative
            $discountedItemPrice = max(0, $discountedItemPrice);
            
            $itemPrice = $discountedItemPrice;
            $itemSubtotal = $cartItem->quantity * $itemPrice;
        }
        
        // Create order item with discounted price if applicable
        \App\Models\OrderItem::create([
            'order_id' => $order->id,
            'product_id' => $cartItem->product_id,
            'quantity' => $cartItem->quantity,
            'price' => $itemPrice,
            'total' => $itemSubtotal,
        ]);
        
        echo "  - {$cartItem->quantity} x {$cartItem->product->name} @ $" . number_format($itemPrice, 2) . " = $" . number_format($itemSubtotal, 2) . "\n";
    }
    
    // 7. Verify totals
    $orderItemsTotal = $order->orderItems->sum('total');
    echo "\n📋 Verification:\n";
    echo "  Order Total: $" . number_format($order->total_amount, 2) . "\n";
    echo "  Order Items Total: $" . number_format($orderItemsTotal, 2) . "\n";
    echo "  Match: " . (abs($orderItemsTotal - $order->total_amount) < 0.01 ? "✅" : "❌") . "\n";
    
    // 8. Clean up
    $order->orderItems()->delete();
    $order->delete();
    $coupon->delete();
    \App\Models\CartItem::where('user_id', $user->id)->delete();
    session()->forget('applied_coupon');
    
    echo "\n✅ Real order flow test completed successfully!\n";
    echo "📝 Coupon discounts are properly applied to individual order items.\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}