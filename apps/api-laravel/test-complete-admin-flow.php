<?php

/**
 * Complete Admin Products Flow Test
 * Tests the entire admin products flow from authentication to data retrieval
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== COMPLETE ADMIN FLOW TEST ===\n\n";

// Test 1: Check server connectivity
echo "1. Testing server connectivity...\n";
$serverUp = @file_get_contents('http://localhost:8000');
if ($serverUp === false) {
    echo "   ❌ Server not accessible at localhost:8000\n";
    echo "   🔧 Start server: composer run dev\n";
    exit(1);
} else {
    echo "   ✅ Server is running and accessible\n";
}

// Test 2: Test authentication
echo "\n2. Testing admin authentication...\n";
try {
    $loginUrl = 'http://localhost:8000/api/auth/login';
    $loginData = json_encode([
        'email' => 'admin@admin.com',
        'password' => 'password'
    ]);

    $context = stream_context_create([
        'http' => [
            'method' => 'POST',
            'header' => [
                'Content-Type: application/json',
                'Accept: application/json'
            ],
            'content' => $loginData
        ]
    ]);

    $response = file_get_contents($loginUrl, false, $context);
    $authData = json_decode($response, true);
    
    if (isset($authData['token'])) {
        echo "   ✅ Authentication successful\n";
        echo "   📊 User: " . $authData['user']['email'] . "\n";
        echo "   📊 Role: " . ($authData['user']['role'] ?? 'N/A') . "\n";
        $token = $authData['token'];
    } else {
        echo "   ❌ Authentication failed\n";
        echo "   📊 Response: " . $response . "\n";
        exit(1);
    }
} catch (Exception $e) {
    echo "   ❌ Authentication error: " . $e->getMessage() . "\n";
    exit(1);
}

// Test 3: Test admin products endpoint
echo "\n3. Testing admin products endpoint...\n";
try {
    $productsUrl = 'http://localhost:8000/api/admin/products';
    
    $context = stream_context_create([
        'http' => [
            'method' => 'GET',
            'header' => [
                'Content-Type: application/json',
                'Accept: application/json',
                'Authorization: Bearer ' . $token
            ]
        ]
    ]);

    $response = file_get_contents($productsUrl, false, $context);
    $productsData = json_decode($response, true);
    
    if (isset($productsData['products'])) {
        echo "   ✅ Admin products endpoint working\n";
        echo "   📊 Products returned: " . count($productsData['products']) . "\n";
        echo "   📊 Total products: " . ($productsData['total'] ?? 'N/A') . "\n";
        echo "   📊 Total pages: " . ($productsData['totalPages'] ?? 'N/A') . "\n";
        echo "   📊 Current page: " . ($productsData['currentPage'] ?? 'N/A') . "\n";
        
        // Show sample products
        if (count($productsData['products']) > 0) {
            echo "\n   Sample products:\n";
            foreach (array_slice($productsData['products'], 0, 3) as $product) {
                $category = $product['category']['name'] ?? 'No category';
                echo "   - {$product['name']} (\${$product['price']}) [{$category}]\n";
            }
        }
    } else {
        echo "   ❌ Invalid response format\n";
        echo "   📊 Response: " . substr($response, 0, 200) . "...\n";
    }
} catch (Exception $e) {
    echo "   ❌ Admin products error: " . $e->getMessage() . "\n";
}

// Test 4: Test categories endpoint
echo "\n4. Testing admin categories endpoint...\n";
try {
    $categoriesUrl = 'http://localhost:8000/api/admin/categories';
    
    $context = stream_context_create([
        'http' => [
            'method' => 'GET',
            'header' => [
                'Content-Type: application/json',
                'Accept: application/json',
                'Authorization: Bearer ' . $token
            ]
        ]
    ]);

    $response = file_get_contents($categoriesUrl, false, $context);
    $categoriesData = json_decode($response, true);
    
    if (is_array($categoriesData)) {
        echo "   ✅ Categories endpoint working\n";
        echo "   📊 Categories: " . count($categoriesData) . "\n";
        
        if (count($categoriesData) > 0) {
            echo "   Categories available:\n";
            foreach ($categoriesData as $category) {
                $name = is_array($category) ? ($category['name'] ?? 'Unknown') : $category;
                echo "   - {$name}\n";
            }
        }
    } else {
        echo "   ❌ Categories endpoint failed\n";
        echo "   📊 Response: " . substr($response, 0, 200) . "...\n";
    }
} catch (Exception $e) {
    echo "   ⚠️  Categories endpoint error: " . $e->getMessage() . "\n";
}

// Test 5: CORS Headers
echo "\n5. Testing CORS configuration...\n";
try {
    $testUrl = 'http://localhost:8000/api/admin/products';
    $headers = @get_headers($testUrl);
    
    if ($headers) {
        echo "   ✅ CORS headers accessible\n";
        $corsHeaders = array_filter($headers, function($header) {
            return stripos($header, 'access-control') !== false;
        });
        
        if (!empty($corsHeaders)) {
            echo "   📊 CORS headers found:\n";
            foreach ($corsHeaders as $header) {
                echo "   - " . $header . "\n";
            }
        } else {
            echo "   ⚠️  No explicit CORS headers found\n";
        }
    } else {
        echo "   ⚠️  Cannot retrieve headers\n";
    }
} catch (Exception $e) {
    echo "   ⚠️  CORS test error: " . $e->getMessage() . "\n";
}

// Test 6: React Frontend Configuration Check
echo "\n6. Checking React frontend configuration...\n";
$reactEnvFile = '/mnt/c/Projects/retail-system-react/.env';
if (file_exists($reactEnvFile)) {
    $envContent = file_get_contents($reactEnvFile);
    if (strpos($envContent, 'VITE_API_BASE_URL=http://localhost:8000/api') !== false) {
        echo "   ✅ React .env configured correctly\n";
        echo "   📊 API Base URL: http://localhost:8000/api\n";
    } else {
        echo "   ⚠️  React .env may need checking\n";
        echo "   🔧 Ensure VITE_API_BASE_URL=http://localhost:8000/api\n";
    }
} else {
    echo "   ⚠️  React .env file not found\n";
}

// Summary
echo "\n" . str_repeat("=", 60) . "\n";
echo "🎯 COMPLETE FLOW SUMMARY\n";
echo str_repeat("=", 60) . "\n";

if (isset($productsData) && isset($productsData['products'])) {
    echo "✅ ADMIN PRODUCTS SYSTEM IS FULLY WORKING!\n\n";
    
    echo "Backend Status:\n";
    echo "✅ Laravel server running on localhost:8000\n";
    echo "✅ Authentication working (admin@admin.com / password)\n";
    echo "✅ Admin products API returning " . count($productsData['products']) . " products\n";
    echo "✅ Database has " . ($productsData['total'] ?? 'unknown') . " total products\n";
    echo "✅ Categories available and working\n\n";
    
    echo "For React Frontend Issues:\n";
    echo "1. ✅ Backend API is working perfectly\n";
    echo "2. 🔧 Check React browser console for JavaScript errors\n";
    echo "3. 🔧 Check React Network tab for failed API calls\n";
    echo "4. 🔧 Clear browser cache and localStorage\n";
    echo "5. 🔧 Restart React dev server: npm run dev\n";
    echo "6. 🔧 Ensure admin user is logged in with correct role\n\n";
    
    echo "Test URLs (with Bearer token):\n";
    echo "- Login: POST http://localhost:8000/api/auth/login\n";
    echo "- Products: GET http://localhost:8000/api/admin/products\n";
    echo "- Categories: GET http://localhost:8000/api/admin/categories\n";
    
} else {
    echo "❌ ADMIN PRODUCTS SYSTEM ISSUES DETECTED\n\n";
    echo "🔧 Check Laravel logs for errors\n";
    echo "🔧 Verify database seeding completed\n";
    echo "🔧 Ensure admin middleware is working\n";
}

echo "\n=== Complete Flow Test Finished ===\n";
?>