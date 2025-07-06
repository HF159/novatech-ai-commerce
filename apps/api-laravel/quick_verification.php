<?php

/**
 * Quick Verification Script for Laravel + React Integration
 * Run this after starting both Laravel and React servers
 */

echo "🔍 Quick Integration Verification\n";
echo "================================\n\n";

// Test basic connectivity
echo "1. Testing Laravel Backend Connectivity...\n";

$baseUrl = 'http://127.0.0.1:8000/api';

// Test basic endpoint
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, $baseUrl . '/products');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 5);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($httpCode === 200) {
    echo "   ✅ Laravel API responding (HTTP $httpCode)\n";
    $data = json_decode($response, true);
    if (isset($data['data'])) {
        echo "   ✅ Products endpoint returning data\n";
    } else {
        echo "   ⚠️  Products endpoint format may need checking\n";
    }
} else {
    echo "   ❌ Laravel API not responding (HTTP $httpCode)\n";
    echo "   💡 Make sure Laravel server is running: php artisan serve\n";
}

echo "\n2. Testing Admin Endpoints...\n";

// Test admin endpoint (should return 401 without auth)
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, $baseUrl . '/admin/dashboard/stats');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 5);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($httpCode === 401) {
    echo "   ✅ Admin endpoints protected (HTTP $httpCode)\n";
} elseif ($httpCode === 200) {
    echo "   ⚠️  Admin endpoints accessible without auth\n";
} else {
    echo "   ❌ Admin endpoints not responding (HTTP $httpCode)\n";
}

echo "\n3. Testing Database Connection...\n";

// Test if we can detect database activity
try {
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $baseUrl . '/categories');
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_TIMEOUT, 5);
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    if ($httpCode === 200) {
        echo "   ✅ Database queries working (Categories endpoint)\n";
    } else {
        echo "   ❌ Database queries may have issues\n";
    }
} catch (Exception $e) {
    echo "   ❌ Database connection issues detected\n";
}

echo "\n4. Checking React Frontend...\n";

// Test if React server is responding
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, 'http://localhost:5173');
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_TIMEOUT, 5);
$response = curl_exec($ch);
$httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($httpCode === 200 && strpos($response, 'vite') !== false) {
    echo "   ✅ React frontend responding (HTTP $httpCode)\n";
} else {
    echo "   ❌ React frontend not responding\n";
    echo "   💡 Make sure React server is running: npm run dev\n";
}

echo "\n📋 Next Steps:\n";
echo "==============\n";

if ($httpCode === 200) {
    echo "✅ Backend: Laravel API is working\n";
    echo "✅ Frontend: React app is running\n\n";
    
    echo "🎯 Ready for integration testing:\n";
    echo "1. Create admin user: php artisan tinker\n";
    echo "2. Open React app: http://localhost:5173\n";
    echo "3. Login with admin credentials\n";
    echo "4. Check for real data (no mock mode warnings)\n\n";
    
    echo "🧪 Run full test suite:\n";
    echo "php test_complete_integration.php\n\n";
} else {
    echo "⚠️  Issues detected. Please check:\n";
    echo "1. Laravel server running: php artisan serve\n";
    echo "2. React server running: npm run dev\n";
    echo "3. Database connection in Laravel .env\n";
    echo "4. No port conflicts\n\n";
}

echo "🎉 Integration Status:\n";
echo "=====================\n";
echo "📱 React Frontend: " . (strpos($response, 'vite') !== false ? "READY" : "CHECK") . "\n";
echo "🔧 Laravel Backend: " . ($httpCode === 200 ? "READY" : "CHECK") . "\n";
echo "🔐 Admin Protection: " . (curl_getinfo($ch, CURLINFO_HTTP_CODE) === 401 ? "WORKING" : "CHECK") . "\n";
echo "💾 Database: " . ($httpCode === 200 ? "CONNECTED" : "CHECK") . "\n\n";

echo "📖 For detailed testing instructions, see:\n";
echo "   MANUAL_TESTING_GUIDE.md\n\n";

echo "🚀 Happy coding!\n";

?>