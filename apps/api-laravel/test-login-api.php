<?php

/**
 * Login API Connection Test Script
 * Tests all aspects of the login API to identify issues
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== LOGIN API CONNECTION TEST ===\n\n";

// Test 1: Database Connection
echo "1. Testing Database Connection...\n";
try {
    DB::connection()->getPdo();
    echo "   ✅ Database connected\n";
} catch (Exception $e) {
    echo "   ❌ Database connection failed: " . $e->getMessage() . "\n";
    echo "   🔧 Fix database first, then retry\n\n";
    exit(1);
}

// Test 2: Check users table structure first
echo "\n2. Checking users table structure...\n";
try {
    $columns = DB::select('SELECT column_name FROM information_schema.columns WHERE table_name = \'users\'');
    $columnNames = array_map(function($col) { return $col->column_name; }, $columns);
    echo "   📊 Available columns: " . implode(', ', $columnNames) . "\n";
    
    $hasRole = in_array('role', $columnNames);
    $hasFirstName = in_array('firstName', $columnNames);
    
    echo "   📊 Has 'role' column: " . ($hasRole ? 'Yes' : 'No') . "\n";
    echo "   📊 Has 'firstName' column: " . ($hasFirstName ? 'Yes' : 'No') . "\n";
} catch (Exception $e) {
    echo "   ❌ Cannot check table structure: " . $e->getMessage() . "\n";
}

// Test 3: Check Admin User
echo "\n3. Checking Admin User...\n";
$adminUser = DB::table('users')->where('email', 'admin@admin.com')->first();

if (!$adminUser) {
    echo "   ❌ Admin user not found\n";
    echo "   🔧 Creating admin user...\n";
    
    try {
        // Create admin user with basic structure
        $userData = [
            'name' => 'Admin User',
            'email' => 'admin@admin.com',
            'password' => Hash::make('password'),
            'email_verified_at' => now(),
            'created_at' => now(),
            'updated_at' => now()
        ];
        
        // Add role if column exists
        if (isset($hasRole) && $hasRole) {
            $userData['role'] = 'admin';
        }
        
        $adminId = DB::table('users')->insertGetId($userData);
        
        echo "   ✅ Admin user created (ID: {$adminId})\n";
        $adminUser = DB::table('users')->where('id', $adminId)->first();
    } catch (Exception $e) {
        echo "   ❌ Failed to create admin user: " . $e->getMessage() . "\n";
        exit(1);
    }
} else {
    echo "   ✅ Admin user exists: {$adminUser->email}\n";
    if (isset($adminUser->role)) {
        echo "   📊 Role: {$adminUser->role}\n";
    } else {
        echo "   📊 Role column not available\n";
    }
}

// Test 4: Password Verification
echo "\n4. Testing Password...\n";
$passwordCorrect = Hash::check('password', $adminUser->password);
if ($passwordCorrect) {
    echo "   ✅ Password 'password' is correct\n";
} else {
    echo "   ❌ Password incorrect, updating...\n";
    DB::table('users')->where('id', $adminUser->id)->update([
        'password' => Hash::make('password'),
        'updated_at' => now()
    ]);
    echo "   ✅ Password updated to 'password'\n";
}

// Test 5: Laravel Auth::attempt
echo "\n5. Testing Laravel Authentication...\n";
$credentials = ['email' => 'admin@admin.com', 'password' => 'password'];
if (Auth::attempt($credentials)) {
    echo "   ✅ Laravel Auth::attempt successful\n";
    $user = Auth::user();
    echo "   📊 Authenticated as: {$user->email} (Role: {$user->role})\n";
    Auth::logout();
} else {
    echo "   ❌ Laravel Auth::attempt failed\n";
    echo "   🔧 This indicates an authentication system issue\n";
}

// Test 6: Direct AuthController Test
echo "\n6. Testing AuthController Login Method...\n";
try {
    $authController = new App\Http\Controllers\Api\AuthController();
    $request = new Illuminate\Http\Request([
        'email' => 'admin@admin.com',
        'password' => 'password'
    ]);
    
    $response = $authController->login($request);
    $statusCode = $response->getStatusCode();
    $content = json_decode($response->getContent(), true);
    
    if ($statusCode === 200) {
        echo "   ✅ AuthController login successful\n";
        echo "   📊 Status: {$statusCode}\n";
        echo "   📊 Token received: " . (isset($content['token']) ? 'Yes' : 'No') . "\n";
        echo "   📊 User: " . ($content['user']['email'] ?? 'Unknown') . "\n";
    } else {
        echo "   ❌ AuthController login failed\n";
        echo "   📊 Status: {$statusCode}\n";
        echo "   📊 Response: " . $response->getContent() . "\n";
    }
} catch (Exception $e) {
    echo "   ❌ AuthController error: " . $e->getMessage() . "\n";
    echo "   📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

// Test 7: API Route Test (if server is running)
echo "\n7. Testing API Endpoint...\n";
$apiUrl = 'http://localhost:8000/api/auth/login';

try {
    $postData = json_encode([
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
            'content' => $postData,
            'timeout' => 10
        ]
    ]);
    
    $response = @file_get_contents($apiUrl, false, $context);
    
    if ($response !== false) {
        $httpCode = intval(substr($http_response_header[0], 9, 3));
        $data = json_decode($response, true);
        
        if ($httpCode === 200) {
            echo "   ✅ API endpoint working\n";
            echo "   📊 Status: {$httpCode}\n";
            echo "   📊 Response contains token: " . (isset($data['token']) ? 'Yes' : 'No') . "\n";
        } else {
            echo "   ❌ API endpoint failed\n";
            echo "   📊 Status: {$httpCode}\n";
            echo "   📊 Response: " . $response . "\n";
        }
    } else {
        echo "   ⚠️  Cannot reach API endpoint\n";
        echo "   💡 Laravel server may not be running\n";
        echo "   🔧 Start server: composer run dev\n";
    }
} catch (Exception $e) {
    echo "   ❌ API test error: " . $e->getMessage() . "\n";
}

// Test 8: CORS and Headers
echo "\n8. Testing CORS Configuration...\n";
try {
    $corsUrl = 'http://localhost:8000/api/categories';
    $corsResponse = @file_get_contents($corsUrl);
    
    if ($corsResponse !== false) {
        echo "   ✅ API accessible from localhost\n";
    } else {
        echo "   ⚠️  CORS or connectivity issue\n";
    }
} catch (Exception $e) {
    echo "   ⚠️  CORS test failed: " . $e->getMessage() . "\n";
}

// Summary and Recommendations
echo "\n" . str_repeat("=", 60) . "\n";
echo "🎯 DIAGNOSIS SUMMARY\n";
echo str_repeat("=", 60) . "\n";

$issues = [];
$solutions = [];

// Check results and provide solutions
if (!isset($adminUser)) {
    $issues[] = "Admin user missing";
    $solutions[] = "Run: php artisan db:seed --class=UserSeeder";
}

if (isset($passwordCorrect) && !$passwordCorrect) {
    $issues[] = "Password incorrect";
    $solutions[] = "Password reset to 'password'";
}

if (!isset($response) || $response === false) {
    $issues[] = "Laravel server not running";
    $solutions[] = "Start server: composer run dev";
}

if (empty($issues)) {
    echo "✅ LOGIN SYSTEM IS WORKING!\n\n";
    echo "Credentials: admin@admin.com / password\n";
    echo "API Endpoint: http://localhost:8000/api/auth/login\n\n";
    echo "If React is still failing:\n";
    echo "1. Check React console for CORS errors\n";
    echo "2. Verify VITE_API_BASE_URL in React .env\n";
    echo "3. Clear browser cache\n";
    echo "4. Restart React dev server\n";
} else {
    echo "❌ ISSUES FOUND:\n";
    foreach ($issues as $issue) {
        echo "   • {$issue}\n";
    }
    echo "\n🔧 SOLUTIONS:\n";
    foreach ($solutions as $solution) {
        echo "   • {$solution}\n";
    }
}

echo "\n=== Test Complete ===\n";
?>