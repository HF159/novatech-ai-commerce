<?php

/**
 * Check Admin User Script - Verify admin user exists and credentials work
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== ADMIN USER CHECK ===\n\n";

try {
    // Check database connection
    echo "1. Testing database connection...\n";
    DB::connection()->getPdo();
    echo "   ✅ Database connected\n\n";
    
    // Check if users table exists
    echo "2. Checking users table...\n";
    if (!Schema::hasTable('users')) {
        echo "   ❌ Users table doesn't exist\n";
        echo "   🔧 Run: php artisan migrate\n\n";
        exit(1);
    }
    echo "   ✅ Users table exists\n";
    
    $userCount = DB::table('users')->count();
    echo "   📊 Total users: {$userCount}\n\n";
    
    // Check for admin user
    echo "3. Checking for admin user...\n";
    $adminUser = DB::table('users')->where('email', 'admin@admin.com')->first();
    
    if (!$adminUser) {
        echo "   ❌ Admin user 'admin@admin.com' not found\n";
        echo "   🔧 Creating admin user...\n";
        
        // Create admin user
        $adminId = DB::table('users')->insertGetId([
            'name' => 'Admin User',
            'firstName' => 'Admin',
            'lastName' => 'User',
            'email' => 'admin@admin.com',
            'password' => Hash::make('password'),
            'role' => 'admin',
            'email_verified_at' => now(),
            'created_at' => now(),
            'updated_at' => now()
        ]);
        
        echo "   ✅ Admin user created with ID: {$adminId}\n";
        $adminUser = DB::table('users')->where('id', $adminId)->first();
    } else {
        echo "   ✅ Admin user found: {$adminUser->email}\n";
        echo "   📊 User details:\n";
        echo "      ID: {$adminUser->id}\n";
        echo "      Name: {$adminUser->name}\n";
        echo "      Email: {$adminUser->email}\n";
        echo "      Role: {$adminUser->role}\n";
        echo "      Created: {$adminUser->created_at}\n";
    }
    
    echo "\n4. Testing password verification...\n";
    
    // Test password
    $passwordCheck = Hash::check('password', $adminUser->password);
    if ($passwordCheck) {
        echo "   ✅ Password 'password' is correct\n";
    } else {
        echo "   ❌ Password 'password' is incorrect\n";
        echo "   🔧 Updating password...\n";
        
        DB::table('users')
            ->where('id', $adminUser->id)
            ->update([
                'password' => Hash::make('password'),
                'updated_at' => now()
            ]);
            
        echo "   ✅ Password updated to 'password'\n";
    }
    
    echo "\n5. Testing Laravel authentication...\n";
    
    // Test Auth::attempt
    $credentials = [
        'email' => 'admin@admin.com',
        'password' => 'password'
    ];
    
    if (Auth::attempt($credentials)) {
        echo "   ✅ Laravel authentication successful\n";
        $user = Auth::user();
        echo "   📊 Authenticated user: {$user->email} (Role: {$user->role})\n";
        Auth::logout(); // Clean up
    } else {
        echo "   ❌ Laravel authentication failed\n";
        echo "   🔧 This indicates a deeper issue\n";
    }
    
    echo "\n6. Checking other admin users...\n";
    $allAdmins = DB::table('users')->where('role', 'admin')->get();
    echo "   📊 Total admin users: " . $allAdmins->count() . "\n";
    
    foreach ($allAdmins as $admin) {
        echo "   👤 {$admin->email} (ID: {$admin->id})\n";
    }
    
    echo "\n" . "=".repeat(50) . "\n";
    echo "🎯 SUMMARY\n";
    echo "=".repeat(50) . "\n";
    
    if ($adminUser && Hash::check('password', $adminUser->password)) {
        echo "✅ Admin user is properly configured\n";
        echo "✅ Credentials: admin@admin.com / password\n";
        echo "✅ Ready for login\n\n";
        echo "If you're still getting 401 errors, check:\n";
        echo "1. Laravel server is running (php artisan serve)\n";
        echo "2. React app is hitting the right URL\n";
        echo "3. CORS configuration in Laravel\n";
        echo "4. Clear Laravel cache: php artisan config:clear\n";
    } else {
        echo "❌ Admin user configuration has issues\n";
        echo "🔧 Try running: php artisan db:seed --class=UserSeeder\n";
    }
    
} catch (Exception $e) {
    echo "💥 Error: " . $e->getMessage() . "\n";
    echo "📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

echo "\n=== Check Complete ===\n";

// Helper function
if (!function_exists('repeat')) {
    function repeat($char, $times = 1) {
        return str_repeat($char, $times);
    }
}
?>