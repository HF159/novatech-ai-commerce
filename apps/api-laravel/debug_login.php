<?php

echo "Debugging login requests...\n\n";

// Test 1: Our working request (what PHP script sends)
echo "=== Test 1: PHP Script Request (Working) ===\n";
$url = 'http://localhost:8000/api/auth/login';
$data = [
    'email' => 'admin@admin.com',
    'password' => 'password'
];

$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $url,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => json_encode($data),
    CURLOPT_HTTPHEADER => [
        'Content-Type: application/json',
        'Accept: application/json',
    ],
    CURLOPT_TIMEOUT => 10
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

echo "HTTP Code: {$httpCode}\n";
echo "Response: " . substr($response, 0, 200) . "...\n\n";

// Test 2: React-like request (with credentials)
echo "=== Test 2: React-like Request (with credentials) ===\n";
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $url,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => json_encode($data),
    CURLOPT_HTTPHEADER => [
        'Content-Type: application/json',
        'Accept: application/json',
        'Origin: http://localhost:5173',
        'Referer: http://localhost:5173/',
    ],
    CURLOPT_COOKIEFILE => '',  // Enable cookie handling
    CURLOPT_TIMEOUT => 10
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

echo "HTTP Code: {$httpCode}\n";
echo "Error: " . ($error ?: 'None') . "\n";
echo "Response: " . substr($response, 0, 200) . "...\n\n";

// Test 3: Check CORS preflight
echo "=== Test 3: CORS Preflight Request ===\n";
$ch = curl_init();
curl_setopt_array($ch, [
    CURLOPT_URL => $url,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_CUSTOMREQUEST => 'OPTIONS',
    CURLOPT_HTTPHEADER => [
        'Origin: http://localhost:5173',
        'Access-Control-Request-Method: POST',
        'Access-Control-Request-Headers: content-type,accept',
    ],
    CURLOPT_TIMEOUT => 10
]);

$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$headers = curl_getinfo($ch, CURLINFO_HEADER_OUT);
curl_close($ch);

echo "HTTP Code: {$httpCode}\n";
echo "Response: {$response}\n";
echo "Request Headers: {$headers}\n\n";

echo "=== Analysis ===\n";
echo "If Test 1 works but Test 2 fails, it's a CORS issue.\n";
echo "If CORS preflight fails, we need to fix CORS middleware.\n";