<?php

/**
 * Laravel AdminCategoryController Test Script
 * 
 * This script performs comprehensive testing of the AdminCategoryController
 * to diagnose 500 Internal Server Error issues.
 * 
 * Run with: php test_category_controller.php
 */

// Set error reporting to catch all errors
error_reporting(E_ALL);
ini_set('display_errors', 1);

echo "=== Laravel AdminCategoryController Test Script ===\n";
echo "Starting comprehensive diagnostics...\n\n";

// Test 1: Bootstrap Laravel Application
echo "1. Testing Laravel Bootstrap...\n";
try {
    require_once __DIR__ . '/bootstrap/app.php';
    echo "✓ Laravel bootstrap loaded successfully\n";
} catch (Exception $e) {
    echo "✗ Laravel bootstrap failed: " . $e->getMessage() . "\n";
    exit(1);
}

// Test 2: Database Connection
echo "\n2. Testing Database Connection...\n";
try {
    $app = require_once __DIR__ . '/bootstrap/app.php';
    $app->make(\Illuminate\Contracts\Console\Kernel::class)->bootstrap();
    
    // Test database connection
    \Illuminate\Support\Facades\DB::connection()->getPdo();
    echo "✓ Database connection successful\n";
    
    // Check if categories table exists
    $tableExists = \Illuminate\Support\Facades\Schema::hasTable('categories');
    if ($tableExists) {
        echo "✓ Categories table exists\n";
        
        // Check table structure
        $columns = \Illuminate\Support\Facades\DB::getSchemaBuilder()->getColumnListing('categories');
        echo "  - Table columns: " . implode(', ', $columns) . "\n";
        
        // Check for records
        $categoryCount = \Illuminate\Support\Facades\DB::table('categories')->count();
        echo "  - Total categories: $categoryCount\n";
    } else {
        echo "✗ Categories table does not exist\n";
    }
    
} catch (Exception $e) {
    echo "✗ Database connection failed: " . $e->getMessage() . "\n";
}

// Test 3: Check Controller Classes
echo "\n3. Testing Controller Classes...\n";
try {
    // Check if AdminCategoryController exists and is loadable
    if (class_exists('App\Http\Controllers\Admin\CategoryController')) {
        echo "✓ AdminCategoryController class exists\n";
        
        // Check if the class methods exist
        $reflection = new ReflectionClass('App\Http\Controllers\Admin\CategoryController');
        $methods = $reflection->getMethods(ReflectionMethod::IS_PUBLIC);
        
        $expectedMethods = ['index', 'show', 'store', 'update', 'destroy', 'tree', 'stats'];
        $existingMethods = array_map(function($method) {
            return $method->getName();
        }, $methods);
        
        echo "  - Available methods: " . implode(', ', $existingMethods) . "\n";
        
        foreach ($expectedMethods as $method) {
            if (in_array($method, $existingMethods)) {
                echo "  ✓ Method '$method' exists\n";
            } else {
                echo "  ✗ Method '$method' missing\n";
            }
        }
    } else {
        echo "✗ AdminCategoryController class not found\n";
    }
    
    // Check CategoryController (API)
    if (class_exists('App\Http\Controllers\Api\CategoryController')) {
        echo "✓ API CategoryController class exists\n";
    } else {
        echo "✗ API CategoryController class not found\n";
    }
    
} catch (Exception $e) {
    echo "✗ Controller class check failed: " . $e->getMessage() . "\n";
}

// Test 4: Check Category Model
echo "\n4. Testing Category Model...\n";
try {
    if (class_exists('App\Models\Category')) {
        echo "✓ Category model exists\n";
        
        // Check model relationships
        $reflection = new ReflectionClass('App\Models\Category');
        $methods = $reflection->getMethods(ReflectionMethod::IS_PUBLIC);
        $methodNames = array_map(function($method) {
            return $method->getName();
        }, $methods);
        
        $expectedRelations = ['products', 'parent', 'children'];
        foreach ($expectedRelations as $relation) {
            if (in_array($relation, $methodNames)) {
                echo "  ✓ Relationship '$relation' exists\n";
            } else {
                echo "  ✗ Relationship '$relation' missing\n";
            }
        }
        
        // Check model scopes
        $expectedScopes = ['scopeActive', 'scopeRoot'];
        foreach ($expectedScopes as $scope) {
            if (in_array($scope, $methodNames)) {
                echo "  ✓ Scope '$scope' exists\n";
            } else {
                echo "  ✗ Scope '$scope' missing\n";
            }
        }
        
    } else {
        echo "✗ Category model not found\n";
    }
} catch (Exception $e) {
    echo "✗ Category model check failed: " . $e->getMessage() . "\n";
}

// Test 5: Test Model Instantiation and Basic Operations
echo "\n5. Testing Model Operations...\n";
try {
    // Try to create a Category instance
    $category = new \App\Models\Category();
    echo "✓ Category model instantiation successful\n";
    
    // Test fillable attributes
    $fillable = $category->getFillable();
    echo "  - Fillable attributes: " . implode(', ', $fillable) . "\n";
    
    // Test casts
    $casts = $category->getCasts();
    echo "  - Casts: " . json_encode($casts) . "\n";
    
    // Test if we can query categories
    $categories = \App\Models\Category::take(5)->get();
    echo "  ✓ Query executed successfully, found " . $categories->count() . " categories\n";
    
    if ($categories->count() > 0) {
        $firstCategory = $categories->first();
        echo "  - Sample category: ID={$firstCategory->id}, Name={$firstCategory->name}\n";
    }
    
} catch (Exception $e) {
    echo "✗ Model operation failed: " . $e->getMessage() . "\n";
}

// Test 6: Test Controller Instantiation
echo "\n6. Testing Controller Instantiation...\n";
try {
    $controller = new \App\Http\Controllers\Admin\CategoryController();
    echo "✓ AdminCategoryController instantiation successful\n";
    
    // Test if controller extends the base Controller
    if ($controller instanceof \App\Http\Controllers\Controller) {
        echo "  ✓ Controller extends base Controller class\n";
    } else {
        echo "  ✗ Controller does not extend base Controller class\n";
    }
    
} catch (Exception $e) {
    echo "✗ Controller instantiation failed: " . $e->getMessage() . "\n";
}

// Test 7: Test Route Resolution
echo "\n7. Testing Route Resolution...\n";
try {
    // Get all routes
    $routes = \Illuminate\Support\Facades\Route::getRoutes();
    
    $adminCategoryRoutes = [];
    foreach ($routes as $route) {
        $uri = $route->uri();
        if (strpos($uri, 'admin/categories') !== false) {
            $adminCategoryRoutes[] = [
                'method' => implode('|', $route->methods()),
                'uri' => $uri,
                'action' => $route->getActionName()
            ];
        }
    }
    
    if (count($adminCategoryRoutes) > 0) {
        echo "✓ Found " . count($adminCategoryRoutes) . " admin category routes:\n";
        foreach ($adminCategoryRoutes as $route) {
            echo "  - {$route['method']} {$route['uri']} -> {$route['action']}\n";
        }
    } else {
        echo "✗ No admin category routes found\n";
    }
    
} catch (Exception $e) {
    echo "✗ Route resolution failed: " . $e->getMessage() . "\n";
}

// Test 8: Test Middleware
echo "\n8. Testing Middleware...\n";
try {
    // Check if sanctum middleware exists
    $middlewareGroups = config('app.middleware_groups', []);
    echo "  - Available middleware groups: " . implode(', ', array_keys($middlewareGroups)) . "\n";
    
    // Check if admin middleware exists
    $middlewareAliases = config('app.middleware_aliases', []);
    if (isset($middlewareAliases['admin'])) {
        echo "  ✓ Admin middleware alias exists: " . $middlewareAliases['admin'] . "\n";
    } else {
        echo "  ✗ Admin middleware alias not found\n";
    }
    
    if (isset($middlewareAliases['sanctum.auth'])) {
        echo "  ✓ Sanctum auth middleware alias exists: " . $middlewareAliases['sanctum.auth'] . "\n";
    } else {
        echo "  ✗ Sanctum auth middleware alias not found\n";
    }
    
} catch (Exception $e) {
    echo "✗ Middleware check failed: " . $e->getMessage() . "\n";
}

// Test 9: Test API Endpoint (if possible)
echo "\n9. Testing API Endpoint...\n";
try {
    // Create a mock request for the index method
    $request = new \Illuminate\Http\Request();
    $controller = new \App\Http\Controllers\Admin\CategoryController();
    
    // Test the index method directly
    $response = $controller->index($request);
    
    if ($response instanceof \Illuminate\Http\JsonResponse) {
        echo "✓ Controller index method executed successfully\n";
        $statusCode = $response->getStatusCode();
        echo "  - Response status code: $statusCode\n";
        
        if ($statusCode === 200) {
            $data = $response->getData(true);
            if (isset($data['data'])) {
                echo "  - Response contains data array\n";
                if (is_array($data['data'])) {
                    echo "  - Data array contains " . count($data['data']) . " items\n";
                }
            }
        }
    } else {
        echo "✗ Controller method did not return JsonResponse\n";
    }
    
} catch (Exception $e) {
    echo "✗ API endpoint test failed: " . $e->getMessage() . "\n";
    echo "  - Error details: " . $e->getTraceAsString() . "\n";
}

// Test 10: Check Dependencies
echo "\n10. Checking Dependencies...\n";
try {
    // Check if required classes exist
    $requiredClasses = [
        'Illuminate\Http\Request',
        'Illuminate\Http\Response',
        'Illuminate\Support\Facades\Validator',
        'Illuminate\Database\Eloquent\Model',
        'Illuminate\Support\Facades\DB'
    ];
    
    foreach ($requiredClasses as $class) {
        if (class_exists($class)) {
            echo "  ✓ $class exists\n";
        } else {
            echo "  ✗ $class not found\n";
        }
    }
    
    // Check if validator rules work
    $validator = \Illuminate\Support\Facades\Validator::make(
        ['name' => 'Test Category'],
        ['name' => 'required|string|max:255']
    );
    
    if ($validator->passes()) {
        echo "  ✓ Validator functionality works\n";
    } else {
        echo "  ✗ Validator functionality failed\n";
    }
    
} catch (Exception $e) {
    echo "✗ Dependencies check failed: " . $e->getMessage() . "\n";
}

// Test 11: Check for Syntax Errors
echo "\n11. Checking for Syntax Errors...\n";
try {
    $controllerFile = __DIR__ . '/app/Http/Controllers/Admin/CategoryController.php';
    if (file_exists($controllerFile)) {
        $syntax = shell_exec("php -l '$controllerFile' 2>&1");
        if (strpos($syntax, 'No syntax errors') !== false) {
            echo "✓ AdminCategoryController syntax is valid\n";
        } else {
            echo "✗ AdminCategoryController syntax errors found:\n";
            echo "  $syntax\n";
        }
    } else {
        echo "✗ AdminCategoryController file not found\n";
    }
    
    $modelFile = __DIR__ . '/app/Models/Category.php';
    if (file_exists($modelFile)) {
        $syntax = shell_exec("php -l '$modelFile' 2>&1");
        if (strpos($syntax, 'No syntax errors') !== false) {
            echo "✓ Category model syntax is valid\n";
        } else {
            echo "✗ Category model syntax errors found:\n";
            echo "  $syntax\n";
        }
    } else {
        echo "✗ Category model file not found\n";
    }
    
} catch (Exception $e) {
    echo "✗ Syntax check failed: " . $e->getMessage() . "\n";
}

// Test 12: Environment and Configuration
echo "\n12. Checking Environment and Configuration...\n";
try {
    echo "  - PHP Version: " . phpversion() . "\n";
    echo "  - Laravel Version: " . app()->version() . "\n";
    echo "  - Environment: " . app()->environment() . "\n";
    echo "  - Debug Mode: " . (config('app.debug') ? 'ON' : 'OFF') . "\n";
    
    // Check database configuration
    $dbConfig = config('database.connections.pgsql');
    echo "  - Database: " . $dbConfig['driver'] . "\n";
    echo "  - Database Host: " . $dbConfig['host'] . "\n";
    echo "  - Database Name: " . $dbConfig['database'] . "\n";
    
} catch (Exception $e) {
    echo "✗ Environment check failed: " . $e->getMessage() . "\n";
}

echo "\n=== Test Summary ===\n";
echo "If any tests failed above, those are likely the causes of the 500 error.\n";
echo "Common issues:\n";
echo "- Database connection problems\n";
echo "- Missing migrations or table structure\n";
echo "- Syntax errors in controller or model files\n";
echo "- Missing dependencies or autoload issues\n";
echo "- Configuration problems\n";
echo "\nFor more detailed error logs, check:\n";
echo "- storage/logs/laravel.log\n";
echo "- Web server error logs\n";
echo "\nTest completed.\n";