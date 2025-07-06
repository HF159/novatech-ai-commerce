<?php

/**
 * Debug Categories - Check if categories exist and API endpoints work
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== Category Debug Report ===\n\n";

try {
    // Test database connection
    DB::connection()->getPdo();
    echo "✓ Database connection successful\n";
    
    // Check if categories table exists
    if (!Schema::hasTable('categories')) {
        echo "✗ Categories table does not exist\n";
        echo "Run: php artisan migrate\n\n";
        exit(1);
    }
    echo "✓ Categories table exists\n";
    
    // Check current categories in database
    $categoriesCount = DB::table('categories')->count();
    echo "📊 Total categories in database: {$categoriesCount}\n";
    
    if ($categoriesCount === 0) {
        echo "❌ No categories found in database!\n";
        echo "🔧 SOLUTION: Run database seeder\n";
        echo "   Command: php artisan db:seed --class=SimpleCategorySeeder\n";
        echo "   Or: php artisan migrate:fresh --seed\n\n";
    } else {
        echo "📋 Categories found:\n";
        $categories = DB::table('categories')
            ->select('id', 'name', 'slug', 'is_active', 'created_at')
            ->get();
            
        foreach ($categories as $category) {
            $status = $category->is_active ? '✅ Active' : '❌ Inactive';
            echo "   {$category->id}. {$category->name} ({$category->slug}) - {$status}\n";
        }
        echo "\n";
    }
    
    // Test Category model
    try {
        $categoryModel = new App\Models\Category();
        echo "✓ Category model loads successfully\n";
        
        // Test if we can retrieve categories using the model
        $modelCategories = App\Models\Category::count();
        echo "✓ Category model can query database: {$modelCategories} categories\n";
        
    } catch (Exception $e) {
        echo "✗ Category model error: " . $e->getMessage() . "\n";
    }
    
    // Test AdminCategoryController
    try {
        $controller = new App\Http\Controllers\Admin\CategoryController();
        echo "✓ AdminCategoryController loads successfully\n";
        
        // Check if required methods exist
        $methods = ['index', 'store', 'update', 'destroy'];
        foreach ($methods as $method) {
            if (method_exists($controller, $method)) {
                echo "✓ Method {$method} exists\n";
            } else {
                echo "✗ Method {$method} missing\n";
            }
        }
        
    } catch (Exception $e) {
        echo "✗ AdminCategoryController error: " . $e->getMessage() . "\n";
    }
    
    // Check products associated with categories
    if ($categoriesCount > 0) {
        echo "\n📦 Products per category:\n";
        $categoryProducts = DB::table('categories')
            ->leftJoin('products', 'categories.id', '=', 'products.category_id')
            ->select('categories.name', DB::raw('COUNT(products.id) as product_count'))
            ->groupBy('categories.id', 'categories.name')
            ->get();
            
        foreach ($categoryProducts as $catProduct) {
            echo "   {$catProduct->name}: {$catProduct->product_count} products\n";
        }
    }
    
    // Check if specific expected categories exist
    echo "\n🔍 Checking expected categories:\n";
    $expectedCategories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
    
    foreach ($expectedCategories as $expected) {
        $exists = DB::table('categories')->where('name', $expected)->exists();
        if ($exists) {
            echo "✅ {$expected}\n";
        } else {
            echo "❌ {$expected} - MISSING\n";
        }
    }
    
} catch (Exception $e) {
    echo "💥 Error: " . $e->getMessage() . "\n";
    echo "📍 File: " . $e->getFile() . ":" . $e->getLine() . "\n";
}

echo "\n=== Debug Complete ===\n";
?>