<?php

echo "Testing basic server connectivity...\n";

// Test 1: Basic URL
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => 'http://localhost:8000',
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 5,
    CURLOPT_FOLLOWLOCATION => true
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

echo "Base URL (http://localhost:8000):\n";
echo "HTTP Code: {$httpCode}\n";
echo "Error: " . ($error ?: 'None') . "\n";
echo "Response length: " . strlen($response) . " bytes\n\n";

// Test 2: API health check
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => 'http://localhost:8000/up',
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 5,
    CURLOPT_HTTPHEADER => ['Accept: application/json']
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

echo "Health check (/up):\n";
echo "HTTP Code: {$httpCode}\n";
echo "Error: " . ($error ?: 'None') . "\n";
echo "Response: " . substr($response, 0, 100) . "\n\n";

// Test 3: Simple API endpoint
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => 'http://localhost:8000/api/categories',
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 5,
    CURLOPT_HTTPHEADER => ['Accept: application/json']
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

echo "Categories API (/api/categories):\n";
echo "HTTP Code: {$httpCode}\n";
echo "Error: " . ($error ?: 'None') . "\n";
echo "Response: " . substr($response, 0, 200) . "\n\n";

if ($httpCode === 200) {
    echo "✅ Basic API is working!\n";
} else {
    echo "❌ API not responding properly\n";
    echo "Check if 'php artisan serve' is running\n";
}