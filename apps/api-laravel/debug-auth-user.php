<?php

/**
 * Debug script for auth/user endpoint issue
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== DEBUG AUTH USER ENDPOINT ===\n\n";

try {
    // Check if users table has firstName/lastName columns
    echo "1. Checking users table structure...\n";
    
    $hasFirstName = Schema::hasColumn('users', 'firstName');
    $hasLastName = Schema::hasColumn('users', 'lastName');
    
    echo "   firstName column exists: " . ($hasFirstName ? '✅' : '❌') . "\n";
    echo "   lastName column exists: " . ($hasLastName ? '✅' : '❌') . "\n";
    
    if (!$hasFirstName || !$hasLastName) {
        echo "\n❌ ISSUE FOUND: Missing firstName/lastName columns\n";
        echo "🔧 Solution: Run the migration again\n";
        echo "   php artisan migrate\n\n";
        exit(1);
    }
    
    echo "\n2. Testing user retrieval...\n";
    
    // Try to get admin user
    $adminUser = App\Models\User::where('email', 'admin@admin.com')->first();
    
    if (!$adminUser) {
        echo "   ❌ Admin user not found\n";
        echo "   🔧 Run: php artisan db:seed --class=UserSeeder\n\n";
        exit(1);
    }
    
    echo "   ✅ Admin user found: {$adminUser->email}\n";
    echo "   📊 User data:\n";
    echo "      ID: {$adminUser->id}\n";
    echo "      Name: {$adminUser->name}\n";
    echo "      FirstName: " . ($adminUser->firstName ?? 'NULL') . "\n";
    echo "      LastName: " . ($adminUser->lastName ?? 'NULL') . "\n";
    echo "      Email: {$adminUser->email}\n";
    echo "      Role: {$adminUser->role}\n";
    
    echo "\n3. Testing user response creation...\n";
    
    try {
        // Test the exact same logic as AuthController
        $userResponse = [
            'id' => $adminUser->id,
            'name' => $adminUser->name,
            'firstName' => $adminUser->firstName ?? explode(' ', $adminUser->name)[0] ?? '',
            'lastName' => $adminUser->lastName ?? (count(explode(' ', $adminUser->name)) > 1 ? explode(' ', $adminUser->name)[1] : ''),
            'email' => $adminUser->email,
            'phone' => $adminUser->phone,
            'role' => $adminUser->role,
            'roles' => [
                [
                    'id' => $adminUser->role,
                    'name' => $adminUser->role,
                    'permissions' => $adminUser->role === 'admin' ? ['*'] : ['user:read']
                ]
            ],
            'permissions' => $adminUser->role === 'admin' ? ['*'] : ['user:read'],
            'isActive' => true,
            'isVerified' => !is_null($adminUser->email_verified_at),
            'cart_items_count' => $adminUser->cart_items_count ?? 0,
            'wishlist_count' => $adminUser->wishlist_count ?? 0,
            'orders_count' => $adminUser->orders_count ?? 0,
            'createdAt' => $adminUser->created_at,
            'updatedAt' => $adminUser->updated_at,
        ];
        
        echo "   ✅ User response created successfully\n";
        echo "   📊 Response structure:\n";
        echo "      firstName: " . $userResponse['firstName'] . "\n";
        echo "      lastName: " . $userResponse['lastName'] . "\n";
        echo "      roles count: " . count($userResponse['roles']) . "\n";
        
    } catch (Exception $e) {
        echo "   ❌ Error creating user response: " . $e->getMessage() . "\n";
        echo "   📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
        throw $e;
    }
    
    echo "\n4. Testing cart/wishlist relationships...\n";
    
    try {
        $cartCount = $adminUser->cartItems()->count();
        $wishlistCount = $adminUser->wishlist()->count();
        $ordersCount = $adminUser->orders()->count();
        
        echo "   ✅ Relationship queries successful\n";
        echo "      Cart items: {$cartCount}\n";
        echo "      Wishlist items: {$wishlistCount}\n";
        echo "      Orders: {$ordersCount}\n";
        
    } catch (Exception $e) {
        echo "   ❌ Relationship query error: " . $e->getMessage() . "\n";
        echo "   📍 This might be the cause of the 500 error\n";
        throw $e;
    }
    
    echo "\n🎉 All tests passed! The auth/user endpoint should work.\n";
    echo "\nIf you're still getting 500 errors, check:\n";
    echo "1. Laravel server logs\n";
    echo "2. Make sure you're sending a valid Bearer token\n";
    echo "3. Clear Laravel cache: php artisan config:clear\n";
    
} catch (Exception $e) {
    echo "\n💥 ERROR FOUND: " . $e->getMessage() . "\n";
    echo "📍 File: " . $e->getFile() . "\n";
    echo "📍 Line: " . $e->getLine() . "\n";
    echo "\nThis is likely the cause of your 500 error.\n";
}

echo "\n=== Debug Complete ===\n";
?>