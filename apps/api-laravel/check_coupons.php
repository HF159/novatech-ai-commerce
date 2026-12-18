<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    $coupons = \App\Models\Coupon::all();
    
    echo "Available coupons:\n";
    foreach ($coupons as $coupon) {
        echo "  - Code: {$coupon->code}, Type: {$coupon->discount_type}, Amount: {$coupon->discount_amount}\n";
    }
    
    if ($coupons->isEmpty()) {
        echo "No coupons found. Creating one...\n";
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
        echo "✅ Created coupon: {$coupon->code}\n";
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}