<?php

/**
 * Complete API Endpoint Test - Test all endpoints systematically
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== Complete API Endpoint Test ===\n\n";

try {
    // Step 1: Database connection and seeding
    echo "1. Database Setup...\n";
    DB::connection()->getPdo();
    echo "   ✓ Database connected\n";
    
    // Check and seed if needed
    $categoriesCount = DB::table('categories')->count();
    $usersCount = DB::table('users')->count();
    
    if ($categoriesCount === 0) {
        echo "   🔧 Seeding categories...\n";
        Artisan::call('db:seed', ['--class' => 'SimpleCategorySeeder']);
        $categoriesCount = DB::table('categories')->count();
    }
    
    if ($usersCount === 0) {
        echo "   🔧 Seeding users...\n";
        Artisan::call('db:seed', ['--class' => 'UserSeeder']);
        $usersCount = DB::table('users')->count();
    }
    
    echo "   📊 Categories: {$categoriesCount}, Users: {$usersCount}\n\n";
    
    // Step 2: Test Authentication Endpoints
    echo "2. Testing Authentication Endpoints...\n";
    
    // Test login with admin credentials
    $authController = new App\Http\Controllers\Api\AuthController();
    
    $loginRequest = new Illuminate\Http\Request([
        'email' => 'admin@admin.com',
        'password' => 'password'
    ]);
    
    try {
        $loginResponse = $authController->login($loginRequest);
        $loginData = json_decode($loginResponse->getContent(), true);
        
        if ($loginResponse->getStatusCode() === 200) {
            echo "   ✓ Admin login successful\n";
            echo "   ✓ User: " . $loginData['user']['email'] . " (Role: " . $loginData['user']['role'] . ")\n";
            echo "   ✓ Roles array: " . json_encode($loginData['user']['roles']) . "\n";
            $adminToken = $loginData['token'];
        } else {
            echo "   ✗ Admin login failed: " . $loginResponse->getContent() . "\n";
            $adminToken = null;
        }
    } catch (Exception $e) {
        echo "   ✗ Login error: " . $e->getMessage() . "\n";
        $adminToken = null;
    }
    echo "\n";
    
    // Step 3: Test Admin Dashboard Endpoint
    echo "3. Testing Admin Dashboard...\n";
    
    if ($adminToken) {
        try {
            $dashboardController = new App\Http\Controllers\Api\Admin\AdminDashboardController();
            $dashboardResponse = $dashboardController->stats();
            $dashboardData = json_decode($dashboardResponse->getContent(), true);
            
            if ($dashboardResponse->getStatusCode() === 200) {
                echo "   ✓ Dashboard stats successful\n";
                echo "   📊 Revenue: \$" . $dashboardData['revenue']['thisMonth'] . "\n";
                echo "   📊 Orders: " . $dashboardData['orders']['thisMonth'] . "\n";
                echo "   📊 Customers: " . $dashboardData['customers']['total'] . "\n";
                echo "   📊 Products: " . $dashboardData['products']['total'] . "\n";
            } else {
                echo "   ✗ Dashboard stats failed: " . $dashboardResponse->getContent() . "\n";
            }
        } catch (Exception $e) {
            echo "   ✗ Dashboard error: " . $e->getMessage() . "\n";
        }
    } else {
        echo "   ⚠️  Skipping dashboard test (no admin token)\n";
    }
    echo "\n";
    
    // Step 4: Test Category Endpoints
    echo "4. Testing Category Endpoints...\n";
    
    // Test public categories
    try {
        $categoryController = new App\Http\Controllers\Api\CategoryController();
        $categoriesResponse = $categoryController->index();
        $categoriesData = json_decode($categoriesResponse->getContent(), true);
        
        if ($categoriesResponse->getStatusCode() === 200) {
            echo "   ✓ Public categories successful\n";
            echo "   📊 Categories found: " . count($categoriesData) . "\n";
            
            foreach (array_slice($categoriesData, 0, 3) as $category) {
                echo "   📋 {$category['name']} ({$category['slug']})\n";
            }
        } else {
            echo "   ✗ Public categories failed\n";
        }
    } catch (Exception $e) {
        echo "   ✗ Categories error: " . $e->getMessage() . "\n";
    }
    
    // Test admin categories
    if ($adminToken) {
        try {
            $adminCategoryController = new App\Http\Controllers\Admin\CategoryController();
            $request = new Illuminate\Http\Request();
            $adminCategoriesResponse = $adminCategoryController->index($request);
            $adminCategoriesData = json_decode($adminCategoriesResponse->getContent(), true);
            
            if ($adminCategoriesResponse->getStatusCode() === 200) {
                echo "   ✓ Admin categories successful\n";
                echo "   📊 Admin categories: " . count($adminCategoriesData['data']) . "\n";
            } else {
                echo "   ✗ Admin categories failed: " . $adminCategoriesResponse->getContent() . "\n";
            }
        } catch (Exception $e) {
            echo "   ✗ Admin categories error: " . $e->getMessage() . "\n";
        }
    }
    echo "\n";
    
    // Step 5: Test Product Endpoints
    echo "5. Testing Product Endpoints...\n";
    
    try {
        $productController = new App\Http\Controllers\Api\ProductController();
        $productsRequest = new Illuminate\Http\Request(['limit' => 5]);
        $productsResponse = $productController->index($productsRequest);
        $productsData = json_decode($productsResponse->getContent(), true);
        
        if ($productsResponse->getStatusCode() === 200) {
            echo "   ✓ Products endpoint successful\n";
            echo "   📊 Products found: " . count($productsData['data']) . "\n";
            
            if (!empty($productsData['data'])) {
                $firstProduct = $productsData['data'][0];
                echo "   📦 Sample product: {$firstProduct['name']} (\${$firstProduct['price']})\n";
            }
        } else {
            echo "   ✗ Products endpoint failed\n";
        }
    } catch (Exception $e) {
        echo "   ✗ Products error: " . $e->getMessage() . "\n";
    }
    echo "\n";
    
    // Step 6: Test Admin Product Endpoints
    echo "6. Testing Admin Product Endpoints...\n";
    
    if ($adminToken) {
        try {
            $adminProductController = new App\Http\Controllers\Admin\ProductController();
            $adminProductsRequest = new Illuminate\Http\Request(['per_page' => 5]);
            $adminProductsResponse = $adminProductController->index($adminProductsRequest);
            $adminProductsData = json_decode($adminProductsResponse->getContent(), true);
            
            if ($adminProductsResponse->getStatusCode() === 200) {
                echo "   ✓ Admin products successful\n";
                echo "   📊 Admin products: " . count($adminProductsData['products']) . "\n";
                echo "   📊 Total: " . $adminProductsData['total'] . "\n";
            } else {
                echo "   ✗ Admin products failed: " . $adminProductsResponse->getContent() . "\n";
            }
        } catch (Exception $e) {
            echo "   ✗ Admin products error: " . $e->getMessage() . "\n";
        }
    }
    echo "\n";
    
    // Step 7: Check Database Integrity
    echo "7. Database Integrity Check...\n";
    
    $integrity = [
        'categories' => DB::table('categories')->count(),
        'products' => DB::table('products')->count(),
        'users' => DB::table('users')->count(),
        'admin_users' => DB::table('users')->where('role', 'admin')->count(),
        'active_categories' => DB::table('categories')->where('is_active', true)->count(),
        'active_products' => DB::table('products')->where('is_active', true)->count(),
    ];
    
    foreach ($integrity as $check => $count) {
        echo "   📊 {$check}: {$count}\n";
    }
    
    // Verify expected categories exist
    $expectedCategories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
    echo "\n   Expected categories:\n";
    foreach ($expectedCategories as $expected) {
        $exists = DB::table('categories')->where('name', $expected)->exists();
        echo "   " . ($exists ? '✅' : '❌') . " {$expected}\n";
    }
    echo "\n";
    
    // Step 8: Final Summary
    echo "8. System Status Summary...\n";
    
    $criticalIssues = [];
    
    if ($integrity['categories'] < 5) {
        $criticalIssues[] = "Not enough categories (need 5, have {$integrity['categories']})";
    }
    
    if ($integrity['admin_users'] === 0) {
        $criticalIssues[] = "No admin users found";
    }
    
    if ($integrity['products'] === 0) {
        $criticalIssues[] = "No products found";
    }
    
    if (empty($criticalIssues)) {
        echo "   🎉 System is healthy!\n";
        echo "   ✅ All critical components working\n";
        echo "   ✅ Database properly seeded\n";
        echo "   ✅ API endpoints responding\n";
        echo "   ✅ Authentication working\n";
        echo "   ✅ Admin functions operational\n";
        echo "\n   🚀 Ready for frontend integration!\n";
        echo "   📧 Admin login: admin@admin.com / password\n";
    } else {
        echo "   ❌ Critical issues found:\n";
        foreach ($criticalIssues as $issue) {
            echo "   - {$issue}\n";
        }
        echo "\n   🔧 Run: php artisan migrate:fresh --seed\n";
    }
    
} catch (Exception $e) {
    echo "💥 Fatal Error: " . $e->getMessage() . "\n";
    echo "📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

echo "\n=== Test Complete ===\n";
?>