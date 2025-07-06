<?php

/**
 * Database Fix Script - Check and fix all database issues
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== Database Fix Script ===\n\n";

try {
    // Step 1: Test database connection
    echo "1. Testing database connection...\n";
    DB::connection()->getPdo();
    echo "   ✓ Database connected successfully\n\n";
    
    // Step 2: Check required tables
    echo "2. Checking required tables...\n";
    $requiredTables = [
        'users' => 'User accounts',
        'categories' => 'Product categories', 
        'products' => 'Product catalog',
        'orders' => 'Customer orders',
        'order_items' => 'Order details',
        'cart_items' => 'Shopping cart',
        'wishlists' => 'User wishlists',
        'reviews' => 'Product reviews'
    ];
    
    $missingTables = [];
    foreach ($requiredTables as $table => $description) {
        if (Schema::hasTable($table)) {
            echo "   ✓ {$table} - {$description}\n";
        } else {
            echo "   ✗ {$table} - {$description} (MISSING)\n";
            $missingTables[] = $table;
        }
    }
    
    if (!empty($missingTables)) {
        echo "\n❌ Missing tables found. Run: php artisan migrate\n";
        exit(1);
    }
    echo "\n";
    
    // Step 3: Check table data
    echo "3. Checking table data...\n";
    $tableStats = [];
    foreach (array_keys($requiredTables) as $table) {
        $count = DB::table($table)->count();
        $tableStats[$table] = $count;
        echo "   📊 {$table}: {$count} records\n";
    }
    echo "\n";
    
    // Step 4: Check if categories need seeding
    if ($tableStats['categories'] === 0) {
        echo "4. Categories table is empty - seeding now...\n";
        try {
            Artisan::call('db:seed', ['--class' => 'SimpleCategorySeeder']);
            echo "   ✓ Categories seeded successfully\n";
            
            $newCategoriesCount = DB::table('categories')->count();
            $newProductsCount = DB::table('products')->count();
            echo "   📊 New categories: {$newCategoriesCount}\n";
            echo "   📊 New products: {$newProductsCount}\n";
            
        } catch (Exception $e) {
            echo "   ✗ Seeding failed: " . $e->getMessage() . "\n";
        }
    } else {
        echo "4. Categories already exist: {$tableStats['categories']} categories\n";
    }
    echo "\n";
    
    // Step 5: Check if users need seeding
    if ($tableStats['users'] === 0) {
        echo "5. Users table is empty - seeding now...\n";
        try {
            Artisan::call('db:seed', ['--class' => 'UserSeeder']);
            echo "   ✓ Users seeded successfully\n";
            
            $newUsersCount = DB::table('users')->count();
            echo "   📊 New users: {$newUsersCount}\n";
            
        } catch (Exception $e) {
            echo "   ✗ User seeding failed: " . $e->getMessage() . "\n";
        }
    } else {
        echo "5. Users already exist: {$tableStats['users']} users\n";
    }
    echo "\n";
    
    // Step 6: Verify admin user exists
    echo "6. Checking admin user...\n";
    $adminUser = DB::table('users')->where('role', 'admin')->first();
    if ($adminUser) {
        echo "   ✓ Admin user found: {$adminUser->email}\n";
    } else {
        echo "   ❌ No admin user found\n";
        echo "   Creating admin user...\n";
        
        try {
            DB::table('users')->insert([
                'name' => 'System Admin',
                'email' => 'admin@admin.com',
                'password' => Hash::make('password'),
                'role' => 'admin',
                'email_verified_at' => now(),
                'created_at' => now(),
                'updated_at' => now(),
            ]);
            echo "   ✓ Admin user created: admin@admin.com / password\n";
        } catch (Exception $e) {
            echo "   ✗ Failed to create admin user: " . $e->getMessage() . "\n";
        }
    }
    echo "\n";
    
    // Step 7: Check order statuses
    echo "7. Checking order statuses...\n";
    $orderStatuses = DB::table('orders')
        ->select('status', DB::raw('COUNT(*) as count'))
        ->groupBy('status')
        ->get();
        
    foreach ($orderStatuses as $status) {
        echo "   📊 {$status->status}: {$status->count} orders\n";
    }
    
    if ($orderStatuses->isEmpty()) {
        echo "   ℹ️  No orders in database\n";
    } else {
        // Check if any orders have 'completed' status (should be 'delivered')
        $completedOrders = DB::table('orders')->where('status', 'completed')->count();
        if ($completedOrders > 0) {
            echo "   ⚠️  Found {$completedOrders} orders with 'completed' status\n";
            echo "   🔧 Updating to 'delivered' status...\n";
            DB::table('orders')->where('status', 'completed')->update(['status' => 'delivered']);
            echo "   ✓ Updated order statuses\n";
        }
    }
    echo "\n";
    
    // Step 8: Test Category model relationships
    echo "8. Testing Category model...\n";
    try {
        $category = App\Models\Category::first();
        if ($category) {
            echo "   ✓ Category model works\n";
            echo "   ✓ Sample category: {$category->name}\n";
            
            // Test relationships
            $productsCount = $category->products()->count();
            $activeProductsCount = $category->activeProducts()->count();
            echo "   ✓ products relationship: {$productsCount} products\n";
            echo "   ✓ activeProducts relationship: {$activeProductsCount} active products\n";
            
        } else {
            echo "   ❌ No categories found\n";
        }
    } catch (Exception $e) {
        echo "   ✗ Category model error: " . $e->getMessage() . "\n";
    }
    echo "\n";
    
    // Step 9: Final verification
    echo "9. Final verification...\n";
    $finalStats = [
        'categories' => DB::table('categories')->count(),
        'products' => DB::table('products')->count(),
        'users' => DB::table('users')->count(),
        'admin_users' => DB::table('users')->where('role', 'admin')->count(),
    ];
    
    foreach ($finalStats as $item => $count) {
        echo "   📊 {$item}: {$count}\n";
    }
    
    // Check for expected categories
    echo "\n   Checking expected categories:\n";
    $expectedCategories = ['Laptops', 'Smartphones', 'Gaming', 'Audio', 'Accessories'];
    $missingCategories = [];
    
    foreach ($expectedCategories as $expected) {
        $exists = DB::table('categories')->where('name', $expected)->exists();
        if ($exists) {
            echo "   ✅ {$expected}\n";
        } else {
            echo "   ❌ {$expected} (MISSING)\n";
            $missingCategories[] = $expected;
        }
    }
    
    echo "\n=== Fix Results ===\n";
    if (empty($missingCategories) && $finalStats['admin_users'] > 0) {
        echo "🎉 Database is ready!\n";
        echo "📧 Admin login: admin@admin.com / password\n";
        echo "🌐 Frontend should work without errors now\n";
    } else {
        echo "❌ Issues remain:\n";
        if (!empty($missingCategories)) {
            echo "   - Missing categories: " . implode(', ', $missingCategories) . "\n";
        }
        if ($finalStats['admin_users'] === 0) {
            echo "   - No admin user found\n";
        }
        echo "🔧 Run: php artisan migrate:fresh --seed\n";
    }
    
} catch (Exception $e) {
    echo "💥 Error: " . $e->getMessage() . "\n";
    echo "📍 " . $e->getFile() . ":" . $e->getLine() . "\n\n";
    echo "🔧 Try:\n";
    echo "   1. Check .env database settings\n";
    echo "   2. Run: php artisan migrate\n";
    echo "   3. Run: php artisan db:seed\n";
}

echo "\n=== End Fix ===\n";
?>