<?php

/**
 * Simple login test
 */

echo "Testing login endpoint...\n";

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
$error = curl_error($ch);
curl_close($ch);

echo "HTTP Code: {$httpCode}\n";
if ($error) {
    echo "Curl Error: {$error}\n";
} else {
    echo "Response: {$response}\n";
}

if ($httpCode === 200) {
    echo "✅ Login successful!\n";
    $data = json_decode($response, true);
    if (isset($data['token'])) {
        echo "Token received: " . substr($data['token'], 0, 20) . "...\n";
    }
} else {
    echo "❌ Login failed\n";
}