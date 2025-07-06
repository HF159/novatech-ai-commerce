<?php

/**
 * Quick test script for AdminCategoryController
 * This script tests the category controller without requiring a full Laravel server
 */

echo "=== Laravel Category Controller Test ===\n\n";

// 1. Test if Laravel bootstrap works
try {
    require_once __DIR__ . '/vendor/autoload.php';
    $app = require_once __DIR__ . '/bootstrap/app.php';
    echo "✓ Laravel bootstrap successful\n";
} catch (Exception $e) {
    echo "✗ Laravel bootstrap failed: " . $e->getMessage() . "\n";
    exit(1);
}

// 2. Test controller existence
try {
    $controllerClass = 'App\Http\Controllers\Admin\CategoryController';
    if (class_exists($controllerClass)) {
        echo "✓ AdminCategoryController class exists\n";
        
        $reflection = new ReflectionClass($controllerClass);
        $methods = ['index', 'store', 'update', 'destroy'];
        
        foreach ($methods as $method) {
            if ($reflection->hasMethod($method)) {
                echo "✓ Method {$method} exists\n";
            } else {
                echo "✗ Method {$method} missing\n";
            }
        }
    } else {
        echo "✗ AdminCategoryController class not found\n";
    }
} catch (Exception $e) {
    echo "✗ Controller check failed: " . $e->getMessage() . "\n";
}

// 3. Test Category model
try {
    $modelClass = 'App\Models\Category';
    if (class_exists($modelClass)) {
        echo "✓ Category model exists\n";
    } else {
        echo "✗ Category model not found\n";
    }
} catch (Exception $e) {
    echo "✗ Model check failed: " . $e->getMessage() . "\n";
}

// 4. Test database connection
try {
    $kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
    $kernel->bootstrap();
    
    $connection = DB::connection();
    $connection->getPdo();
    echo "✓ Database connection successful\n";
    
    // Check if categories table exists
    $hasTable = Schema::hasTable('categories');
    if ($hasTable) {
        echo "✓ Categories table exists\n";
        
        // Check if we can query categories
        $count = DB::table('categories')->count();
        echo "✓ Categories table accessible (contains {$count} records)\n";
    } else {
        echo "✗ Categories table does not exist\n";
    }
    
} catch (Exception $e) {
    echo "✗ Database check failed: " . $e->getMessage() . "\n";
}

// 5. Test that the issues we fixed are resolved
try {
    // Test the order table total_amount column
    $hasOrdersTotalAmount = Schema::hasColumn('orders', 'total_amount');
    if ($hasOrdersTotalAmount) {
        echo "✓ Orders table has 'total_amount' column\n";
    } else {
        echo "✗ Orders table missing 'total_amount' column\n";
    }
    
    // Test users table has role column
    $hasUsersRole = Schema::hasColumn('users', 'role');
    if ($hasUsersRole) {
        echo "✓ Users table has 'role' column\n";
    } else {
        echo "✗ Users table missing 'role' column\n";
    }
    
} catch (Exception $e) {
    echo "✗ Column check failed: " . $e->getMessage() . "\n";
}

echo "\n=== Test Complete ===\n";
echo "If all tests pass, the category management should work!\n";