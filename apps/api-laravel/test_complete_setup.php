<?php

/**
 * Complete Setup Test - Test the entire category system end-to-end
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== Complete Category System Test ===\n\n";

try {
    // Step 1: Test database connection
    echo "1. Testing database connection...\n";
    DB::connection()->getPdo();
    echo "   ✓ Database connected successfully\n\n";
    
    // Step 2: Check tables exist
    echo "2. Checking required tables...\n";
    $requiredTables = ['categories', 'products', 'users'];
    foreach ($requiredTables as $table) {
        if (Schema::hasTable($table)) {
            echo "   ✓ {$table} table exists\n";
        } else {
            echo "   ✗ {$table} table missing\n";
            echo "   Run: php artisan migrate\n";
            exit(1);
        }
    }
    echo "\n";
    
    // Step 3: Check if categories are seeded
    echo "3. Checking categories in database...\n";
    $categoriesCount = DB::table('categories')->count();
    echo "   Total categories: {$categoriesCount}\n";
    
    if ($categoriesCount === 0) {
        echo "   ❌ No categories found! Running seeder...\n";
        
        // Run the seeder
        Artisan::call('db:seed', ['--class' => 'SimpleCategorySeeder']);
        echo "   ✓ Categories seeded successfully\n";
        
        // Recheck count
        $categoriesCount = DB::table('categories')->count();
        echo "   New total categories: {$categoriesCount}\n";
    }
    
    // Step 4: List current categories
    echo "\n4. Current categories:\n";
    $categories = DB::table('categories')
        ->select('id', 'name', 'slug', 'is_active')
        ->orderBy('id')
        ->get();
        
    foreach ($categories as $category) {
        $status = $category->is_active ? '✅' : '❌';
        echo "   {$status} {$category->id}. {$category->name} ({$category->slug})\n";
    }
    
    // Step 5: Check products per category
    echo "\n5. Products per category:\n";
    $categoryProducts = DB::table('categories')
        ->leftJoin('products', 'categories.id', '=', 'products.category_id')
        ->select('categories.name', DB::raw('COUNT(products.id) as product_count'))
        ->groupBy('categories.id', 'categories.name')
        ->orderBy('categories.id')
        ->get();
        
    foreach ($categoryProducts as $catProduct) {
        echo "   📦 {$catProduct->name}: {$catProduct->product_count} products\n";
    }
    
    // Step 6: Test Category model
    echo "\n6. Testing Category model...\n";
    try {
        $categoryModel = App\Models\Category::first();
        if ($categoryModel) {
            echo "   ✓ Category model works\n";
            echo "   ✓ Sample category: {$categoryModel->name}\n";
            
            // Test the new activeProducts relationship
            $activeProductsCount = $categoryModel->activeProducts()->count();
            echo "   ✓ activeProducts relationship works: {$activeProductsCount} active products\n";
        } else {
            echo "   ❌ No categories found via model\n";
        }
    } catch (Exception $e) {
        echo "   ✗ Category model error: " . $e->getMessage() . "\n";
    }
    
    // Step 7: Test AdminCategoryController
    echo "\n7. Testing AdminCategoryController...\n";
    try {
        $controller = new App\Http\Controllers\Admin\CategoryController();
        echo "   ✓ AdminCategoryController loads\n";
        
        // Test the index method with a mock request
        $request = new Illuminate\Http\Request();
        $response = $controller->index($request);
        
        if ($response instanceof Illuminate\Http\JsonResponse) {
            $data = $response->getData(true);
            if (isset($data['data']) && is_array($data['data'])) {
                echo "   ✓ Index method returns correct format\n";
                echo "   ✓ Categories in response: " . count($data['data']) . "\n";
                
                if (count($data['data']) > 0) {
                    $firstCategory = $data['data'][0];
                    $requiredFields = ['id', 'name', 'slug', 'is_active', 'products_count'];
                    foreach ($requiredFields as $field) {
                        if (isset($firstCategory[$field])) {
                            echo "   ✓ Field '{$field}' present\n";
                        } else {
                            echo "   ✗ Field '{$field}' missing\n";
                        }
                    }
                }
            } else {
                echo "   ✗ Index method returns wrong format\n";
            }
        } else {
            echo "   ✗ Index method doesn't return JSON response\n";
        }
        
    } catch (Exception $e) {
        echo "   ✗ AdminCategoryController error: " . $e->getMessage() . "\n";
        echo "   📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
    }
    
    // Step 8: Test admin user exists
    echo "\n8. Checking admin user...\n";
    $adminUser = DB::table('users')->where('role', 'admin')->first();
    if ($adminUser) {
        echo "   ✓ Admin user found: {$adminUser->email}\n";
    } else {
        echo "   ❌ No admin user found\n";
        echo "   Run: php artisan db:seed --class=UserSeeder\n";
    }
    
    echo "\n=== Test Results ===\n";
    echo "Categories: {$categoriesCount}\n";
    echo "Expected: Laptops, Smartphones, Gaming, Audio, Accessories\n";
    
    // Check if all expected categories exist
    $expectedCategories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
    $missingCategories = [];
    
    foreach ($expectedCategories as $expected) {
        $exists = DB::table('categories')->where('name', $expected)->exists();
        if (!$exists) {
            $missingCategories[] = $expected;
        }
    }
    
    if (empty($missingCategories)) {
        echo "✅ All expected categories present!\n";
        echo "🎉 System should work correctly now!\n";
    } else {
        echo "❌ Missing categories: " . implode(', ', $missingCategories) . "\n";
        echo "🔧 Run: php artisan migrate:fresh --seed\n";
    }
    
} catch (Exception $e) {
    echo "💥 Fatal Error: " . $e->getMessage() . "\n";
    echo "📍 File: " . $e->getFile() . ":" . $e->getLine() . "\n\n";
    echo "🔧 Possible solutions:\n";
    echo "   1. Check database connection in .env\n";
    echo "   2. Run: php artisan migrate\n";
    echo "   3. Run: php artisan db:seed\n";
}

echo "\n=== End Test ===\n";
?>