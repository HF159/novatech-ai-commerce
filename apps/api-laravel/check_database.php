<?php

echo "🗄️  Database Connection Check\n";
echo "=============================\n\n";

// Check if we're in a Laravel environment
if (!file_exists('artisan')) {
    echo "❌ Not in Laravel directory. Please run from Laravel project root.\n";
    exit(1);
}

echo "1. Checking database configuration...\n";

// Load Laravel environment
require 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
    $kernel->bootstrap();

    // Test database connection
    echo "2. Testing database connection...\n";
    
    $connection = DB::connection();
    $pdo = $connection->getPdo();
    
    if ($pdo) {
        echo "   ✅ Database connected successfully\n";
        
        // Check if tables exist
        echo "\n3. Checking required tables...\n";
        
        $tables = ['users', 'products', 'categories', 'orders', 'cart_items', 'wishlists'];
        $missingTables = [];
        
        foreach ($tables as $table) {
            try {
                $exists = Schema::hasTable($table);
                if ($exists) {
                    echo "   ✅ Table '$table' exists\n";
                } else {
                    echo "   ❌ Table '$table' missing\n";
                    $missingTables[] = $table;
                }
            } catch (Exception $e) {
                echo "   ❌ Error checking table '$table': " . $e->getMessage() . "\n";
                $missingTables[] = $table;
            }
        }
        
        if (empty($missingTables)) {
            echo "\n✅ All required tables exist!\n";
            
            // Check if we have data
            echo "\n4. Checking for sample data...\n";
            $productCount = DB::table('products')->count();
            $categoryCount = DB::table('categories')->count();
            $userCount = DB::table('users')->count();
            
            echo "   Products: $productCount\n";
            echo "   Categories: $categoryCount\n";
            echo "   Users: $userCount\n";
            
            if ($productCount == 0 || $categoryCount == 0) {
                echo "\n⚠️  No sample data found. Run: php artisan db:seed\n";
            } else {
                echo "\n✅ Sample data exists!\n";
            }
            
            // Check for admin user
            $adminCount = DB::table('users')->where('role', 'admin')->count();
            if ($adminCount == 0) {
                echo "\n⚠️  No admin user found. Create one with:\n";
                echo "   php artisan tinker\n";
                echo "   User::create(['name' => 'Admin', 'email' => 'admin@admin.com', 'password' => bcrypt('password'), 'role' => 'admin']);\n";
            } else {
                echo "\n✅ Admin user exists!\n";
            }
            
        } else {
            echo "\n❌ Missing tables detected. Run:\n";
            echo "   php artisan migrate:fresh --seed\n";
        }
        
    } else {
        echo "   ❌ Database connection failed\n";
    }
    
} catch (Exception $e) {
    echo "   ❌ Database error: " . $e->getMessage() . "\n";
    echo "\n💡 Common solutions:\n";
    echo "1. Check .env file database configuration\n";
    echo "2. Ensure database server is running\n";
    echo "3. Run: php artisan migrate:fresh --seed\n";
}

echo "\n🎯 Ready for API testing!\n";

?>