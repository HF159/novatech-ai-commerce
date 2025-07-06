<?php

/**
 * Test Server and API Endpoints
 * Tests if server is running and admin products endpoint works
 */

echo "=== SERVER & API TEST ===\n\n";

// Test 1: Test Login and Get Token
echo "1. Testing login to get authentication token...\n";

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
        'content' => $loginData,
        'timeout' => 10
    ]
]);

$loginResponse = @file_get_contents($loginUrl, false, $context);

if ($loginResponse === false) {
    echo "   ❌ Cannot connect to server at localhost:8000\n";
    echo "   🔧 Make sure Laravel server is running: composer run dev\n";
    echo "   🔧 Check if port 8000 is available\n\n";
    
    echo "=== TROUBLESHOOTING STEPS ===\n";
    echo "1. Start server: composer run dev\n";
    echo "2. Wait for 'Server running on [http://127.0.0.1:8000]' message\n";
    echo "3. Keep server running in separate terminal\n";
    echo "4. Then test admin products page in React\n";
    exit(1);
}

$loginData = json_decode($loginResponse, true);
$httpCode = 200; // Assume success if we got a response

if (isset($loginData['token'])) {
    echo "   ✅ Login successful\n";
    echo "   📊 Token received\n";
    $token = $loginData['token'];
} else {
    echo "   ❌ Login failed\n";
    echo "   📊 Response: " . $loginResponse . "\n";
    exit(1);
}

// Test 2: Test Admin Products Endpoint
echo "\n2. Testing admin products endpoint with authentication...\n";

$productsUrl = 'http://localhost:8000/api/admin/products';

$context = stream_context_create([
    'http' => [
        'method' => 'GET',
        'header' => [
            'Content-Type: application/json',
            'Accept: application/json',
            'Authorization: Bearer ' . $token
        ],
        'timeout' => 10
    ]
]);

$productsResponse = @file_get_contents($productsUrl, false, $context);

if ($productsResponse === false) {
    echo "   ❌ Admin products endpoint failed\n";
    echo "   🔧 Check server logs for errors\n";
} else {
    $productsData = json_decode($productsResponse, true);
    
    if (isset($productsData['products'])) {
        echo "   ✅ Admin products endpoint working\n";
        echo "   📊 Products returned: " . count($productsData['products']) . "\n";
        echo "   📊 Total products: " . ($productsData['total'] ?? 'N/A') . "\n";
        echo "   📊 Current page: " . ($productsData['currentPage'] ?? 'N/A') . "\n";
        echo "   📊 Total pages: " . ($productsData['totalPages'] ?? 'N/A') . "\n";
        
        if (count($productsData['products']) > 0) {
            echo "\n   Sample products:\n";
            foreach (array_slice($productsData['products'], 0, 3) as $product) {
                echo "   - {$product['name']} (\${$product['price']})\n";
            }
        }
    } else {
        echo "   ❌ Invalid response format\n";
        echo "   📊 Response: " . substr($productsResponse, 0, 200) . "...\n";
    }
}

// Test 3: Test Categories Endpoint
echo "\n3. Testing categories endpoint...\n";

$categoriesUrl = 'http://localhost:8000/api/admin/categories';

$context = stream_context_create([
    'http' => [
        'method' => 'GET',
        'header' => [
            'Content-Type: application/json',
            'Accept: application/json',
            'Authorization: Bearer ' . $token
        ],
        'timeout' => 10
    ]
]);

$categoriesResponse = @file_get_contents($categoriesUrl, false, $context);

if ($categoriesResponse !== false) {
    $categoriesData = json_decode($categoriesResponse, true);
    echo "   ✅ Categories endpoint working\n";
    echo "   📊 Categories: " . count($categoriesData) . "\n";
} else {
    echo "   ⚠️  Categories endpoint issue\n";
}

// Summary
echo "\n" . str_repeat("=", 50) . "\n";
echo "🎯 TEST RESULTS\n";
echo str_repeat("=", 50) . "\n";

if (isset($productsData) && isset($productsData['products'])) {
    echo "✅ SERVER IS RUNNING AND WORKING!\n\n";
    echo "API Endpoints Status:\n";
    echo "✅ Login: http://localhost:8000/api/auth/login\n";
    echo "✅ Admin Products: http://localhost:8000/api/admin/products\n";
    echo "✅ Authentication: Bearer token working\n\n";
    
    echo "For React Admin Panel:\n";
    echo "1. Ensure React is running: npm run dev\n";
    echo "2. Check VITE_API_BASE_URL=http://localhost:8000/api\n";
    echo "3. Login with: admin@admin.com / password\n";
    echo "4. Admin products page should load " . count($productsData['products']) . " products\n";
} else {
    echo "❌ API ISSUES DETECTED\n";
    echo "🔧 Check server logs for errors\n";
    echo "🔧 Ensure database is properly seeded\n";
}

echo "\n=== Test Complete ===\n";
?>