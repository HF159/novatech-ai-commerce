<?php

/**
 * Simple API Test - Test category endpoints without full Laravel bootstrap
 */

echo "=== Simple API Test ===\n\n";

// Test 1: Check if we can reach the Laravel server
echo "1. Testing Laravel server...\n";
$baseUrl = 'http://localhost:8000';

$context = stream_context_create([
    'http' => [
        'timeout' => 5,
        'method' => 'GET'
    ]
]);

$response = @file_get_contents($baseUrl, false, $context);
if ($response !== false) {
    echo "   ✓ Laravel server is running\n";
} else {
    echo "   ✗ Laravel server is not responding\n";
    echo "   Start with: php artisan serve\n\n";
    exit(1);
}

// Test 2: Test public categories endpoint
echo "\n2. Testing public categories endpoint...\n";
$categoriesUrl = $baseUrl . '/api/categories';

$response = @file_get_contents($categoriesUrl, false, $context);
if ($response !== false) {
    echo "   ✓ Public categories endpoint accessible\n";
    $data = json_decode($response, true);
    if (is_array($data)) {
        echo "   ✓ Returns valid JSON\n";
        echo "   📊 Categories found: " . count($data) . "\n";
        
        if (count($data) > 0) {
            echo "   📋 Sample categories:\n";
            foreach (array_slice($data, 0, 3) as $category) {
                if (isset($category['name'])) {
                    echo "      - {$category['name']}\n";
                }
            }
        }
    } else {
        echo "   ⚠️  Response is not valid JSON\n";
    }
} else {
    echo "   ✗ Public categories endpoint failed\n";
}

// Test 3: Test admin categories endpoint (will fail without auth, but should give 401 not 500)
echo "\n3. Testing admin categories endpoint (expect 401)...\n";
$adminCategoriesUrl = $baseUrl . '/api/admin/categories/all';

$response = @file_get_contents($adminCategoriesUrl, false, $context);
$httpCode = 'unknown';

if (isset($http_response_header)) {
    foreach ($http_response_header as $header) {
        if (strpos($header, 'HTTP/') === 0) {
            $httpCode = $header;
            break;
        }
    }
}

echo "   📡 HTTP Response: {$httpCode}\n";

if (strpos($httpCode, '401') !== false) {
    echo "   ✓ Admin endpoint requires authentication (correct)\n";
} elseif (strpos($httpCode, '500') !== false) {
    echo "   ✗ Admin endpoint has server error (needs fixing)\n";
} elseif (strpos($httpCode, '200') !== false) {
    echo "   ⚠️  Admin endpoint accessible without auth (security issue?)\n";
} else {
    echo "   ❓ Unexpected response code\n";
}

echo "\n=== Test Results ===\n";
echo "If Laravel server is running and public endpoints work,\n";
echo "the main issue is likely database seeding.\n\n";
echo "Next steps:\n";
echo "1. Run: php artisan db:seed --class=SimpleCategorySeeder\n";
echo "2. Login to admin panel and check /admin/categories\n";
echo "3. Check if categories appear in frontend navigation\n";

echo "\n=== End Test ===\n";
?>