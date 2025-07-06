<?php

echo "🔍 Investigating Category-Product Relationships\n";
echo "=============================================\n\n";

if (!file_exists('artisan')) {
    echo "❌ Not in Laravel directory. Please run from Laravel project root.\n";
    exit(1);
}

require 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
    $kernel->bootstrap();

    // 1. Check categories in database
    echo "1. CATEGORIES IN DATABASE:\n";
    echo "==========================\n";
    $categories = DB::table('categories')->select('id', 'name', 'parent_id', 'is_active')->get();
    
    foreach ($categories as $category) {
        $type = $category->parent_id ? ' (subcategory)' : ' (main category)';
        $status = $category->is_active ? '✅' : '❌';
        echo "   {$status} ID: {$category->id} - {$category->name}{$type}\n";
    }
    
    $totalCategories = $categories->count();
    echo "\n   Total categories: {$totalCategories}\n\n";

    // 2. Check products and their category assignments
    echo "2. PRODUCT-CATEGORY DISTRIBUTION:\n";
    echo "==================================\n";
    $productCategoryStats = DB::table('products')
        ->join('categories', 'products.category_id', '=', 'categories.id')
        ->select('categories.id', 'categories.name', DB::raw('COUNT(products.id) as product_count'))
        ->where('products.is_active', true)
        ->groupBy('categories.id', 'categories.name')
        ->orderBy('product_count', 'desc')
        ->get();
    
    foreach ($productCategoryStats as $stat) {
        echo "   Category: {$stat->name} (ID: {$stat->id}) - {$stat->product_count} products\n";
    }
    
    // 3. Check total products
    $totalProducts = DB::table('products')->where('is_active', true)->count();
    echo "\n   Total active products: {$totalProducts}\n\n";

    // 4. Check for products without categories
    echo "3. PRODUCTS WITHOUT VALID CATEGORIES:\n";
    echo "=====================================\n";
    $orphanProducts = DB::table('products')
        ->leftJoin('categories', 'products.category_id', '=', 'categories.id')
        ->whereNull('categories.id')
        ->select('products.id', 'products.name', 'products.category_id')
        ->get();
    
    if ($orphanProducts->count() > 0) {
        echo "   ⚠️  Found {$orphanProducts->count()} products with invalid category assignments:\n";
        foreach ($orphanProducts as $product) {
            echo "     - Product ID: {$product->id}, Name: {$product->name}, Category ID: {$product->category_id}\n";
        }
    } else {
        echo "   ✅ All products have valid category assignments\n";
    }

    // 5. Check React frontend category mapping
    echo "\n4. REACT FRONTEND CATEGORY EXPECTATIONS:\n";
    echo "=======================================\n";
    $expectedCategories = [
        'Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories',
        'Tablets', 'Headphones', 'Smart Watches', 'Cameras', 'Smart Home'
    ];
    
    foreach ($expectedCategories as $expected) {
        $found = $categories->where('name', $expected)->first();
        if ($found) {
            $productCount = DB::table('products')->where('category_id', $found->id)->where('is_active', true)->count();
            echo "   ✅ {$expected} (ID: {$found->id}) - {$productCount} products\n";
        } else {
            echo "   ❌ {$expected} - NOT FOUND\n";
        }
    }

    // 6. Check if all products appear in all categories (the reported issue)
    echo "\n5. CATEGORY FILTERING ANALYSIS:\n";
    echo "===============================\n";
    
    // Test API endpoint simulation
    echo "   Simulating category filtering:\n";
    foreach ($categories->take(5) as $category) {
        $productsInCategory = DB::table('products')
            ->where('category_id', $category->id)
            ->where('is_active', true)
            ->count();
        echo "     - Filter by '{$category->name}' should return {$productsInCategory} products\n";
    }

    // 7. Check admin controller categories endpoint
    echo "\n6. ADMIN CONTROLLER CATEGORIES:\n";
    echo "===============================\n";
    $adminCategories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
    echo "   Admin controller returns these hardcoded categories:\n";
    foreach ($adminCategories as $adminCat) {
        $dbCategory = $categories->where('name', $adminCat)->first();
        if ($dbCategory) {
            echo "     ✅ {$adminCat} (matches DB ID: {$dbCategory->id})\n";
        } else {
            echo "     ❌ {$adminCat} (NOT in database)\n";
        }
    }

    echo "\n7. ISSUE DIAGNOSIS:\n";
    echo "===================\n";
    
    // Check if the issue is in category filtering logic
    $sampleCategory = $categories->first();
    if ($sampleCategory) {
        $productsInCategory = DB::table('products')->where('category_id', $sampleCategory->id)->count();
        $allProducts = DB::table('products')->count();
        
        if ($productsInCategory == $allProducts) {
            echo "   ❌ ISSUE CONFIRMED: All products ({$allProducts}) are assigned to category '{$sampleCategory->name}'\n";
            echo "      This suggests a seeding or assignment problem.\n";
        } else {
            echo "   ✅ Categories are properly distributed\n";
            echo "      Category '{$sampleCategory->name}' has {$productsInCategory} out of {$allProducts} total products\n";
        }
    }

} catch (Exception $e) {
    echo "   ❌ Error: " . $e->getMessage() . "\n";
}

echo "\n🎯 Investigation complete!\n";

?>