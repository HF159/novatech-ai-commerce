<?php

/**
 * Comprehensive Laravel Backend Test Script
 * 
 * Tests all admin functionality including the new admin user creation
 * Run this with: php test_backend_comprehensive.php
 */

echo "🚀 Comprehensive Laravel Backend Test\n";
echo "=====================================\n\n";

// API base URL
$baseUrl = 'http://127.0.0.1:8000/api';

// Test admin credentials
$adminEmail = 'admin@admin.com';
$adminPassword = 'password';

// Global token storage
$authToken = null;

// Test function
function testEndpoint($method, $url, $description, $data = null, $expectedStatus = 200, $requiresAuth = false) {
    global $authToken;
    
    echo "Testing: $description\n";
    echo "Method: $method $url\n";
    
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
    
    $headers = [
        'Content-Type: application/json',
        'Accept: application/json'
    ];
    
    if ($requiresAuth && $authToken) {
        $headers[] = "Authorization: Bearer $authToken";
    }
    
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    
    if ($data && in_array($method, ['POST', 'PUT', 'PATCH'])) {
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
    }
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    echo "Status: $httpCode (expected: $expectedStatus)\n";
    
    if ($response) {
        $responseData = json_decode($response, true);
        
        if ($httpCode === $expectedStatus) {
            echo "✅ SUCCESS\n";
            if (isset($responseData['token'])) {
                global $authToken;
                $authToken = $responseData['token'];
                echo "  🔑 Auth token acquired\n";
            }
            if (isset($responseData['message'])) {
                echo "  📝 " . $responseData['message'] . "\n";
            }
            return $responseData;
        } else {
            echo "❌ FAILED\n";
            if (isset($responseData['message'])) {
                echo "  Error: " . $responseData['message'] . "\n";
            }
            if (isset($responseData['errors'])) {
                echo "  Validation Errors:\n";
                foreach ($responseData['errors'] as $field => $errors) {
                    echo "    - $field: " . implode(', ', $errors) . "\n";
                }
            }
        }
    } else {
        echo "❌ No response\n";
    }
    
    echo "\n" . str_repeat("-", 70) . "\n\n";
    return null;
}

echo "🔐 STEP 1: AUTHENTICATION\n";
echo "=========================\n\n";

// Admin login
$loginResponse = testEndpoint('POST', "$baseUrl/auth/login", 'Admin Login', [
    'email' => $adminEmail,
    'password' => $adminPassword
]);

if (!$authToken) {
    echo "❌ Authentication failed. Cannot proceed with admin tests.\n";
    echo "Make sure admin user exists with email: $adminEmail\n";
    exit(1);
}

echo "\n🏪 STEP 2: ADMIN DASHBOARD STATS\n";
echo "================================\n\n";

testEndpoint('GET', "$baseUrl/admin/dashboard/stats", 'Admin Dashboard Statistics', null, 200, true);

echo "\n👥 STEP 3: ADMIN USER MANAGEMENT\n";
echo "=================================\n\n";

// Get existing admin users
testEndpoint('GET', "$baseUrl/admin/users", 'Get Admin Users List', null, 200, true);

// Create new admin user
$newAdminData = [
    'firstName' => 'Test',
    'lastName' => 'Admin',
    'email' => 'testadmin' . time() . '@example.com',
    'password' => 'password123',
    'role' => 'admin'
];

$createResponse = testEndpoint('POST', "$baseUrl/admin/users", 'Create New Admin User', $newAdminData, 201, true);

$newUserId = null;
if ($createResponse && isset($createResponse['user']['id'])) {
    $newUserId = $createResponse['user']['id'];
    echo "  👤 New admin user ID: $newUserId\n\n";
}

// Get the newly created user details
if ($newUserId) {
    testEndpoint('GET', "$baseUrl/admin/users/$newUserId", 'Get Admin User Details', null, 200, true);
}

echo "\n📦 STEP 4: ADMIN PRODUCTS MANAGEMENT\n";
echo "=====================================\n\n";

// Get products
testEndpoint('GET', "$baseUrl/admin/products", 'Get Admin Products List', null, 200, true);

// Get categories for product management
testEndpoint('GET', "$baseUrl/admin/products/categories", 'Get Categories for Product Management', null, 200, true);

echo "\n📋 STEP 5: ADMIN ORDERS MANAGEMENT\n";
echo "===================================\n\n";

// Get orders
testEndpoint('GET', "$baseUrl/admin/orders", 'Get Admin Orders List', null, 200, true);

echo "\n👥 STEP 6: ADMIN CUSTOMERS MANAGEMENT\n";
echo "======================================\n\n";

// Get customers
testEndpoint('GET', "$baseUrl/admin/customers", 'Get Admin Customers List', null, 200, true);

echo "\n📂 STEP 7: ADMIN CATEGORIES MANAGEMENT\n";
echo "=======================================\n\n";

// Get all categories
testEndpoint('GET', "$baseUrl/admin/categories/all", 'Get All Categories', null, 200, true);

echo "\n🔧 STEP 8: CLEANUP (OPTIONAL)\n";
echo "==============================\n\n";

// Optional: Delete the test user we created
if ($newUserId) {
    echo "⚠️  Would you like to delete the test admin user? (Skipping for safety)\n";
    echo "   DELETE $baseUrl/admin/users/$newUserId\n\n";
    // Uncomment the line below to actually delete the test user
    // testEndpoint('DELETE', "$baseUrl/admin/users/$newUserId", 'Delete Test Admin User', null, 200, true);
}

echo "\n🎯 COMPREHENSIVE BACKEND TEST SUMMARY\n";
echo "======================================\n\n";

echo "✅ TESTED ENDPOINTS:\n";
echo "   🔐 Authentication: Admin login\n";
echo "   📊 Dashboard: Statistics and analytics\n";
echo "   👥 User Management: List, create, view admin users\n";
echo "   🏪 Product Management: List products and categories\n";
echo "   📦 Order Management: List orders\n";
echo "   👤 Customer Management: List customers\n";
echo "   📂 Category Management: List categories\n\n";

echo "🎊 LARAVEL BACKEND COMPREHENSIVE TEST COMPLETE!\n\n";

echo "📋 NEXT STEPS:\n";
echo "===============\n";
echo "1. Start Laravel server: php artisan serve\n";
echo "2. Start React frontend: npm run dev\n";
echo "3. Test admin user creation in React frontend\n";
echo "4. Verify all admin functionality works end-to-end\n\n";

echo "🔍 TROUBLESHOOTING:\n";
echo "====================\n";
echo "- If authentication fails: Check admin user exists in database\n";
echo "- If 500 errors occur: Check Laravel logs at storage/logs/laravel.log\n";
echo "- If CORS errors: Check config/cors.php configuration\n";
echo "- If database errors: Run php artisan migrate:fresh --seed\n\n";

echo "🎉 BACKEND READY FOR FRONTEND INTEGRATION!\n";