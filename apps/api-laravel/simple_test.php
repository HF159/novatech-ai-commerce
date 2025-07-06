<?php

echo "🔍 Simple Laravel API Test\n";
echo "=========================\n\n";

echo "Testing Laravel server at http://127.0.0.1:8000...\n\n";

// Test 1: Basic Laravel server
echo "1. Testing Laravel server homepage...\n";
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, 'http://127.0.0.1:8000');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

if ($httpCode === 200) {
    echo "   ✅ Laravel server responding (HTTP $httpCode)\n";
} else {
    echo "   ❌ Laravel server not responding (HTTP $httpCode)\n";
    if ($error) {
        echo "   Error: $error\n";
    }
}

// Test 2: API Products endpoint
echo "\n2. Testing Products API endpoint...\n";
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, 'http://127.0.0.1:8000/api/products');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    'Accept: application/json',
    'Content-Type: application/json'
]);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$error = curl_error($ch);
curl_close($ch);

if ($httpCode === 200) {
    echo "   ✅ Products API responding (HTTP $httpCode)\n";
    $data = json_decode($response, true);
    if ($data) {
        if (isset($data['data'])) {
            echo "   ✅ Products data found (" . count($data['data']) . " products)\n";
        } else {
            echo "   ⚠️  Response format: " . json_encode(array_keys($data)) . "\n";
        }
    } else {
        echo "   ⚠️  Invalid JSON response\n";
    }
} else {
    echo "   ❌ Products API not responding (HTTP $httpCode)\n";
    if ($error) {
        echo "   Error: $error\n";
    }
    if ($response) {
        echo "   Response: " . substr($response, 0, 200) . "...\n";
    }
}

// Test 3: Categories endpoint
echo "\n3. Testing Categories API endpoint...\n";
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, 'http://127.0.0.1:8000/api/categories');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    'Accept: application/json',
    'Content-Type: application/json'
]);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($httpCode === 200) {
    echo "   ✅ Categories API responding (HTTP $httpCode)\n";
} else {
    echo "   ❌ Categories API not responding (HTTP $httpCode)\n";
}

// Test 4: Admin endpoint (should be protected)
echo "\n4. Testing Admin endpoint protection...\n";
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, 'http://127.0.0.1:8000/api/admin/dashboard/stats');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 10);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    'Accept: application/json',
    'Content-Type: application/json'
]);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($httpCode === 401) {
    echo "   ✅ Admin endpoints properly protected (HTTP $httpCode)\n";
} elseif ($httpCode === 500) {
    echo "   ⚠️  Server error on admin endpoint (HTTP $httpCode)\n";
    echo "   💡 This might be a database issue\n";
} else {
    echo "   ❌ Admin endpoint response: HTTP $httpCode\n";
}

echo "\n📋 Summary:\n";
echo "===========\n";
if ($httpCode >= 200 && $httpCode < 300) {
    echo "✅ Laravel backend is working!\n";
    echo "🎯 Next steps:\n";
    echo "1. Create admin user: php artisan tinker\n";
    echo "2. Test React integration: http://localhost:5173\n";
    echo "3. Run full test: php test_complete_integration.php\n";
} else {
    echo "❌ Issues detected. Check:\n";
    echo "1. Laravel server is running: php artisan serve\n";
    echo "2. Database is connected and migrated\n";
    echo "3. .env file is configured properly\n";
}

echo "\n🚀 Ready for React integration!\n";

?>