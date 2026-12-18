<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "🎫 Available Valid Coupons:\n";
    echo "=" . str_repeat("=", 50) . "\n";
    
    // Get all active coupons that haven't expired and haven't reached usage limit
    $coupons = \App\Models\Coupon::where('is_active', true)
        ->where(function($query) {
            $query->whereNull('expires_at')
                ->orWhere('expires_at', '>', now());
        })
        ->where(function($query) {
            $query->whereNull('usage_limit')
                ->orWhereColumn('used_count', '<', 'usage_limit');
        })
        ->get();
    
    if ($coupons->isEmpty()) {
        echo "❌ No valid coupons found. Creating a new one...\n\n";
        
        // Create a new valid coupon
        $coupon = \App\Models\Coupon::create([
            'code' => 'VALID20',
            'discount_type' => 'percentage',
            'discount_amount' => 20,
            'minimum_order_amount' => 0,
            'usage_limit' => 100,
            'used_count' => 0,
            'is_active' => true,
            'expires_at' => now()->addDays(30),
            'description' => 'Valid test coupon - 20% off'
        ]);
        
        echo "✅ Created new coupon: {$coupon->code}\n";
        $coupons = collect([$coupon]);
    }
    
    foreach ($coupons as $coupon) {
        $usageText = $coupon->usage_limit 
            ? "{$coupon->used_count}/{$coupon->usage_limit}" 
            : "{$coupon->used_count}/unlimited";
        
        $expiresText = $coupon->expires_at 
            ? $coupon->expires_at->format('Y-m-d H:i:s') 
            : 'Never';
        
        echo "📋 Coupon Code: {$coupon->code}\n";
        echo "   Type: {$coupon->discount_type}\n";
        echo "   Amount: {$coupon->discount_amount}" . ($coupon->discount_type === 'percentage' ? '%' : '$') . "\n";
        echo "   Usage: {$usageText}\n";
        echo "   Expires: {$expiresText}\n";
        echo "   Status: " . ($coupon->is_active ? "✅ Active" : "❌ Inactive") . "\n";
        echo "   Description: " . ($coupon->description ?: 'No description') . "\n";
        echo "   " . str_repeat("-", 40) . "\n";
    }
    
    // Show the first valid coupon prominently
    $firstCoupon = $coupons->first();
    if ($firstCoupon) {
        echo "\n🎯 READY TO USE:\n";
        echo "┌" . str_repeat("─", 48) . "┐\n";
        echo "│ Coupon Code: {$firstCoupon->code}" . str_repeat(" ", 48 - 14 - strlen($firstCoupon->code)) . "│\n";
        echo "│ Discount: {$firstCoupon->discount_amount}" . ($firstCoupon->discount_type === 'percentage' ? '%' : '$') . " off" . str_repeat(" ", 48 - 11 - strlen($firstCoupon->discount_amount) - 4) . "│\n";
        echo "└" . str_repeat("─", 48) . "┘\n";
        
        echo "\n📝 How to use:\n";
        echo "1. Frontend: Enter '{$firstCoupon->code}' in the coupon input field\n";
        echo "2. API: POST /api/coupons/validate with {\"code\":\"{$firstCoupon->code}\"}\n";
        echo "3. API: POST /api/coupons/apply with {\"code\":\"{$firstCoupon->code}\"}\n";
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}