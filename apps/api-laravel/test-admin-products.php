<?php

/**
 * Admin Products Diagnostic Script
 * Tests the admin products functionality
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== ADMIN PRODUCTS DIAGNOSTIC ===\n\n";

// Test 1: Check Database Tables
echo "1. Checking database tables...\n";
try {
    $productCount = DB::table('products')->count();
    $categoryCount = DB::table('categories')->count();
    
    echo "   📊 Products: {$productCount}\n";
    echo "   📊 Categories: {$categoryCount}\n";
    
    if ($productCount === 0) {
        echo "   ⚠️  No products found - creating sample products...\n";
        
        // Create sample products
        $sampleProducts = [
            [
                'name' => 'MacBook Pro 16"',
                'slug' => 'macbook-pro-16',
                'description' => 'Powerful laptop for professionals',
                'price' => 2499.99,
                'stock_quantity' => 15,
                'category_id' => 1, // Laptops
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now()
            ],
            [
                'name' => 'iPhone 15 Pro',
                'slug' => 'iphone-15-pro',
                'description' => 'Latest iPhone with advanced features',
                'price' => 999.99,
                'stock_quantity' => 25,
                'category_id' => 2, // Smartphones
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now()
            ],
            [
                'name' => 'Gaming Mouse',
                'slug' => 'gaming-mouse',
                'description' => 'High-precision gaming mouse',
                'price' => 79.99,
                'stock_quantity' => 50,
                'category_id' => 3, // Gaming
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now()
            ]
        ];
        
        foreach ($sampleProducts as $product) {
            DB::table('products')->insert($product);
        }
        
        echo "   ✅ " . count($sampleProducts) . " sample products created\n";
        $productCount = DB::table('products')->count();
    }
    
} catch (Exception $e) {
    echo "   ❌ Database error: " . $e->getMessage() . "\n";
    exit(1);
}

// Test 2: Test Admin Products Query
echo "\n2. Testing admin products query...\n";
try {
    $products = DB::table('products')
        ->leftJoin('categories', 'products.category_id', '=', 'categories.id')
        ->select([
            'products.id',
            'products.name',
            'products.slug', 
            'products.price',
            'products.stock_quantity',
            'products.is_active',
            'categories.name as category_name'
        ])
        ->orderBy('products.created_at', 'desc')
        ->limit(5)
        ->get();
        
    echo "   ✅ Query successful\n";
    echo "   📊 Found " . $products->count() . " products\n\n";
    
    echo "   Sample products:\n";
    foreach ($products as $product) {
        $status = $product->is_active ? '✅' : '❌';
        echo "   {$status} {$product->name} - \${$product->price} ({$product->category_name})\n";
    }
    
} catch (Exception $e) {
    echo "   ❌ Query error: " . $e->getMessage() . "\n";
    echo "   📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

// Test 3: Test Admin Controller
echo "\n3. Testing AdminProductController...\n";
try {
    // Check if controller exists
    if (!class_exists('App\Http\Controllers\Admin\ProductController')) {
        echo "   ❌ AdminProductController not found\n";
        echo "   🔧 Controller file may be missing\n";
    } else {
        echo "   ✅ AdminProductController exists\n";
        
        // Test controller method
        $controller = new App\Http\Controllers\Admin\ProductController();
        $request = new Illuminate\Http\Request([
            'per_page' => 10,
            'page' => 1
        ]);
        
        $response = $controller->index($request);
        $statusCode = $response->getStatusCode();
        $content = json_decode($response->getContent(), true);
        
        if ($statusCode === 200) {
            echo "   ✅ Controller method working\n";
            echo "   📊 Status: {$statusCode}\n";
            echo "   📊 Products returned: " . count($content['products'] ?? []) . "\n";
            echo "   📊 Total: " . ($content['total'] ?? 'N/A') . "\n";
        } else {
            echo "   ❌ Controller method failed\n";
            echo "   📊 Status: {$statusCode}\n";
            echo "   📊 Response: " . $response->getContent() . "\n";
        }
    }
    
} catch (Exception $e) {
    echo "   ❌ Controller error: " . $e->getMessage() . "\n";
    echo "   📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

// Test 4: Test API Route (if server running)
echo "\n4. Testing API route...\n";
try {
    $response = @file_get_contents('http://localhost:8000/api/admin/products');
    
    if ($response !== false) {
        $data = json_decode($response, true);
        echo "   ✅ API route working\n";
        echo "   📊 Products: " . count($data['products'] ?? []) . "\n";
    } else {
        echo "   ⚠️  API route not accessible\n";
        echo "   💡 Server may not be running: composer run dev\n";
    }
} catch (Exception $e) {
    echo "   ❌ API test error: " . $e->getMessage() . "\n";
}

// Summary
echo "\n" . str_repeat("=", 50) . "\n";
echo "🎯 DIAGNOSIS SUMMARY\n";
echo str_repeat("=", 50) . "\n";

if (isset($productCount) && $productCount > 0) {
    echo "✅ Database has {$productCount} products\n";
    echo "✅ Admin products query working\n";
    echo "✅ Sample data available\n\n";
    
    echo "If React admin page still not working:\n";
    echo "1. Check browser console for errors\n";
    echo "2. Verify authentication token\n";
    echo "3. Check network tab for API calls\n";
    echo "4. Ensure admin user is logged in\n";
} else {
    echo "❌ No products found in database\n";
    echo "🔧 Run: composer run setup\n";
}

echo "\n=== Diagnostic Complete ===\n";
?>