<?php

/**
 * Database Status Check Script
 * Checks if database is properly configured and tables exist
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== DATABASE STATUS CHECK ===\n\n";

try {
    // Test database connection
    echo "1. Testing database connection...\n";
    $pdo = DB::connection()->getPdo();
    echo "   ✅ Database connection successful\n";
    echo "   📊 Database: " . config('database.connections.pgsql.database') . "\n";
    echo "   🔗 Host: " . config('database.connections.pgsql.host') . "\n\n";
    
    // Check if key tables exist
    echo "2. Checking if tables exist...\n";
    
    $requiredTables = [
        'users',
        'categories', 
        'products',
        'orders',
        'order_items',
        'cart_items',
        'wishlists',
        'reviews'
    ];
    
    $existingTables = [];
    $missingTables = [];
    
    foreach ($requiredTables as $table) {
        if (Schema::hasTable($table)) {
            $existingTables[] = $table;
            $count = DB::table($table)->count();
            echo "   ✅ {$table} (records: {$count})\n";
        } else {
            $missingTables[] = $table;
            echo "   ❌ {$table} (missing)\n";
        }
    }
    
    echo "\n";
    
    // Check categories specifically
    echo "3. Checking categories data...\n";
    if (in_array('categories', $existingTables)) {
        $categories = DB::table('categories')->get(['id', 'name', 'is_active']);
        if ($categories->count() > 0) {
            echo "   📋 Categories found:\n";
            foreach ($categories as $category) {
                $status = $category->is_active ? '✅' : '❌';
                echo "   {$status} {$category->name} (ID: {$category->id})\n";
            }
        } else {
            echo "   ⚠️  Categories table exists but is empty\n";
        }
    } else {
        echo "   ❌ Categories table doesn't exist\n";
    }
    
    echo "\n";
    
    // Check admin user
    echo "4. Checking admin user...\n";
    if (in_array('users', $existingTables)) {
        $adminUser = DB::table('users')->where('email', 'admin@admin.com')->first();
        if ($adminUser) {
            echo "   ✅ Admin user exists: {$adminUser->email} (Role: {$adminUser->role})\n";
        } else {
            echo "   ⚠️  Admin user not found\n";
        }
    } else {
        echo "   ❌ Users table doesn't exist\n";
    }
    
    echo "\n";
    
    // Summary and recommendations
    echo "=== SUMMARY ===\n";
    
    if (empty($missingTables)) {
        echo "✅ All required tables exist\n";
        
        if (DB::table('categories')->count() > 0 && DB::table('users')->where('email', 'admin@admin.com')->exists()) {
            echo "✅ Database is properly seeded\n";
            echo "🎉 Your database is ready!\n\n";
            echo "You can now:\n";
            echo "1. Start Laravel: composer run dev\n";
            echo "2. Start React: npm run dev\n";
            echo "3. Login to admin: admin@admin.com / password\n";
        } else {
            echo "⚠️  Tables exist but data is missing\n";
            echo "🔧 Run seeding:\n";
            echo "   php artisan db:seed --class=SimpleCategorySeeder\n";
            echo "   php artisan db:seed --class=UserSeeder\n";
        }
    } else {
        echo "❌ Missing tables: " . implode(', ', $missingTables) . "\n";
        echo "🔧 Run migration:\n";
        echo "   php artisan migrate:fresh\n";
        echo "   php artisan db:seed --class=SimpleCategorySeeder\n";
        echo "   php artisan db:seed --class=UserSeeder\n";
    }
    
} catch (Exception $e) {
    echo "💥 Database Error: " . $e->getMessage() . "\n\n";
    echo "🔧 Possible solutions:\n";
    echo "1. Check if PostgreSQL is running\n";
    echo "2. Verify database 'ecommerce_db' exists\n";
    echo "3. Check .env database credentials\n";
    echo "4. Run: php artisan config:clear\n";
}

echo "\n=== Check Complete ===\n";
?>