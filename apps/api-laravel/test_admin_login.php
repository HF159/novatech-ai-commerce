<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Testing admin login and coupon creation...\n";
    
    // 1. Check if admin user exists
    $admin = \App\Models\User::where('email', 'admin@admin.com')->first();
    if (!$admin) {
        echo "❌ Admin user not found. Please run: php artisan migrate:fresh --seed\n";
        exit(1);
    }
    
    echo "✅ Admin user found: {$admin->name} (Role: {$admin->role})\n";
    
    // 2. Test login API
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, 'http://localhost:8000/api/auth/login');
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode([
        'email' => 'admin@admin.com',
        'password' => 'password'
    ]));
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        'Content-Type: application/json',
        'Accept: application/json'
    ]);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    echo "🔐 Login Result: HTTP {$httpCode}\n";
    
    if ($httpCode == 200) {
        $loginData = json_decode($response, true);
        $token = $loginData['token'];
        echo "✅ Login successful! Token: " . substr($token, 0, 20) . "...\n";
        
        // 3. Test admin coupon creation
        $ch = curl_init();
        curl_setopt($ch, CURLOPT_URL, 'http://localhost:8000/api/admin/coupons/quick-create');
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode([
            'discount_amount' => 15,
            'discount_type' => 'percentage',
            'expires_in_hours' => 48,
            'description' => 'Test coupon from PHP script'
        ]));
        curl_setopt($ch, CURLOPT_HTTPHEADER, [
            'Content-Type: application/json',
            'Accept: application/json',
            'Authorization: Bearer ' . $token
        ]);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        
        $response = curl_exec($ch);
        $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);
        
        echo "🎫 Coupon Creation Result: HTTP {$httpCode}\n";
        
        if ($httpCode == 201) {
            $couponData = json_decode($response, true);
            echo "✅ Coupon created successfully!\n";
            echo "  Code: {$couponData['coupon']['code']}\n";
            echo "  Discount: {$couponData['coupon']['discount_amount']}% off\n";
            echo "  Expires: {$couponData['coupon']['expires_at']}\n";
            
            // Clean up
            $coupon = \App\Models\Coupon::find($couponData['coupon']['id']);
            if ($coupon) {
                $coupon->delete();
                echo "✅ Test coupon cleaned up\n";
            }
        } else {
            echo "❌ Coupon creation failed!\n";
            echo "Response: {$response}\n";
        }
        
    } else {
        echo "❌ Login failed!\n";
        echo "Response: {$response}\n";
    }
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
}

echo "\n📋 For Postman:\n";
echo "1. POST http://localhost:8000/api/auth/login\n";
echo "   Body: {\"email\":\"admin@admin.com\",\"password\":\"password\"}\n";
echo "2. POST http://localhost:8000/api/admin/coupons/quick-create\n";
echo "   Headers: Authorization: Bearer YOUR_TOKEN\n";
echo "   Body: {\"discount_amount\":20,\"discount_type\":\"percentage\"}\n";