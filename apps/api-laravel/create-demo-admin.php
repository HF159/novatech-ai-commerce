<?php

/**
 * Create Demo Admin User Script
 * Run this script to create the admin@example.com demo user
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== CREATING DEMO ADMIN USER ===\n\n";

try {
    // Check if user already exists
    $existingUser = DB::table('users')->where('email', 'admin@example.com')->first();
    
    if ($existingUser) {
        echo "✅ Demo admin user already exists!\n";
        echo "   Email: admin@example.com\n";
        echo "   Password: password\n";
        echo "   Role: " . $existingUser->role . "\n\n";
    } else {
        // Create the demo admin user
        DB::table('users')->insert([
            'name' => 'Demo Admin',
            'email' => 'admin@example.com',
            'password' => Hash::make('password'),
            'role' => 'admin',
            'phone' => '+1234567890',
            'email_verified_at' => now(),
            'created_at' => now(),
            'updated_at' => now(),
        ]);
        
        echo "✅ Demo admin user created successfully!\n";
        echo "   Email: admin@example.com\n";
        echo "   Password: password\n";
        echo "   Role: admin\n\n";
    }
    
    // Show all admin users
    echo "📋 All admin users in the system:\n";
    $adminUsers = DB::table('users')->where('role', 'admin')->get(['name', 'email', 'created_at']);
    
    foreach ($adminUsers as $user) {
        echo "   - {$user->name} ({$user->email})\n";
    }
    
    echo "\n" . str_repeat("=", 50) . "\n";
    echo "🎉 DEMO ADMIN SETUP COMPLETE!\n";
    echo str_repeat("=", 50) . "\n";
    
} catch (Exception $e) {
    echo "💥 Error: " . $e->getMessage() . "\n";
    echo "📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

echo "\n=== Setup Complete ===\n";
?>