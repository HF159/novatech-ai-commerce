<?php

/**
 * Debug Test Script - Quick diagnostic
 */

echo "🔍 Debugging System Issues\n";
echo "==========================\n\n";

// Test 1: Check if server is responding
echo "1. Testing server connectivity...\n";
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => 'http://localhost:8000/api/products',
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 10,
    CURLOPT_HTTPHEADER => [
        'Accept: application/json',
        'Content-Type: application/json'
    ]
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

echo "HTTP Code: {$httpCode}\n";
echo "Response: " . substr($response, 0, 200) . "...\n";
if ($error) {
    echo "Curl Error: {$error}\n";
}

echo "\n2. Raw curl test:\n";
echo "Run this command to test manually:\n";
echo "curl -X GET \"http://localhost:8000/api/products\" -H \"Accept: application/json\"\n\n";

// Test 2: Check if we can reach any endpoint
echo "3. Testing simple endpoint...\n";
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => 'http://localhost:8000',
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 5,
    CURLOPT_FOLLOWLOCATION => true
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

echo "Base URL HTTP Code: {$httpCode}\n";
echo "Response length: " . strlen($response) . " characters\n\n";

echo "🔧 Next steps:\n";
echo "1. Make sure Laravel server is running: php artisan serve\n";
echo "2. Check if the server is accessible at http://localhost:8000\n";
echo "3. Verify database connection\n";
echo "4. Check Laravel logs for errors\n";