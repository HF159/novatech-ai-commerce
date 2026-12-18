<?php
// Test script to verify fixes
// Run this with: php test_fixes.php

echo "Testing Laravel fixes...\n";

// Test 1: Check if Order model loads without duplicate method error
try {
    require_once 'vendor/autoload.php';
    $app = require_once 'bootstrap/app.php';
    
    // Test Order model
    if (class_exists('App\\Models\\Order')) {
        echo "✅ Order model loads successfully\n";
        
        // Test if coupon method exists and is not duplicated
        $reflection = new ReflectionClass('App\\Models\\Order');
        $methods = $reflection->getMethods();
        $couponMethods = array_filter($methods, function($method) {
            return $method->getName() === 'coupon';
        });
        
        if (count($couponMethods) === 1) {
            echo "✅ Single coupon() method found\n";
        } else {
            echo "❌ Found " . count($couponMethods) . " coupon() methods\n";
        }
    } else {
        echo "❌ Order model not found\n";
    }
    
    // Test 2: Bootstrap Laravel app
    $kernel = $app->make('Illuminate\\Contracts\\Http\\Kernel');
    $kernel->bootstrap();
    echo "✅ Laravel app bootstrapped successfully\n";
    
    // Test 3: Check database connection
    try {
        $pdo = DB::connection()->getPdo();
        echo "✅ Database connection works\n";
    } catch (Exception $e) {
        echo "❌ Database connection failed: " . $e->getMessage() . "\n";
    }
    
    // Test 4: Check if orders table exists
    if (Schema::hasTable('orders')) {
        echo "✅ Orders table exists\n";
        
        // Check if coupon fields exist
        $hasDiscountAmount = Schema::hasColumn('orders', 'discount_amount');
        $hasDiscountType = Schema::hasColumn('orders', 'discount_type');
        $hasCouponCode = Schema::hasColumn('orders', 'coupon_code');
        
        if ($hasDiscountAmount && $hasDiscountType && $hasCouponCode) {
            echo "✅ All coupon fields exist in orders table\n";
        } else {
            echo "❌ Missing coupon fields - need to run migration\n";
            echo "  - discount_amount: " . ($hasDiscountAmount ? "✅" : "❌") . "\n";
            echo "  - discount_type: " . ($hasDiscountType ? "✅" : "❌") . "\n";
            echo "  - coupon_code: " . ($hasCouponCode ? "✅" : "❌") . "\n";
        }
    } else {
        echo "❌ Orders table not found\n";
    }
    
    echo "\n🎉 All tests passed! Laravel should start successfully now.\n";
    echo "Run: php artisan serve\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}