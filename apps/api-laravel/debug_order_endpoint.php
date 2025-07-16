<?php
// Debug script to test order endpoint
// Run this with: php debug_order_endpoint.php

require_once 'vendor/autoload.php';

// Test if basic Laravel app loads
try {
    $app = require_once 'bootstrap/app.php';
    echo "✅ Laravel app loaded successfully\n";
    
    // Test if Order model exists
    if (class_exists('App\\Models\\Order')) {
        echo "✅ Order model exists\n";
    } else {
        echo "❌ Order model not found\n";
    }
    
    // Test if OrderController exists
    if (class_exists('App\\Http\\Controllers\\Api\\OrderController')) {
        echo "✅ OrderController exists\n";
    } else {
        echo "❌ OrderController not found\n";
    }
    
    // Test if CouponService exists
    if (class_exists('App\\Services\\CouponService')) {
        echo "✅ CouponService exists\n";
    } else {
        echo "❌ CouponService not found\n";
    }
    
    // Test database connection
    $kernel = $app->make('Illuminate\\Contracts\\Http\\Kernel');
    $kernel->bootstrap();
    
    // Test if we can connect to DB
    try {
        $pdo = DB::connection()->getPdo();
        echo "✅ Database connection successful\n";
    } catch (Exception $e) {
        echo "❌ Database connection failed: " . $e->getMessage() . "\n";
    }
    
    // Test if orders table exists
    try {
        $tableExists = Schema::hasTable('orders');
        if ($tableExists) {
            echo "✅ Orders table exists\n";
        } else {
            echo "❌ Orders table not found\n";
        }
    } catch (Exception $e) {
        echo "❌ Error checking orders table: " . $e->getMessage() . "\n";
    }
    
    // Test if coupons table exists
    try {
        $tableExists = Schema::hasTable('coupons');
        if ($tableExists) {
            echo "✅ Coupons table exists\n";
        } else {
            echo "❌ Coupons table not found\n";
        }
    } catch (Exception $e) {
        echo "❌ Error checking coupons table: " . $e->getMessage() . "\n";
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}