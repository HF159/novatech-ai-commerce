<?php

/**
 * System Setup Checker
 * Run this to verify your Laravel setup
 */

require_once 'vendor/autoload.php';

echo "🔍 Laravel System Setup Check\n";
echo "=============================\n\n";

// Load Laravel app
try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
    $kernel->bootstrap();
    echo "✅ Laravel application loaded successfully\n";
} catch (Exception $e) {
    echo "❌ Laravel application failed to load: " . $e->getMessage() . "\n";
    exit(1);
}

// Test database connection
echo "\n📊 Testing Database Connection...\n";
try {
    $pdo = DB::connection()->getPdo();
    echo "✅ Database connected successfully\n";
    echo "   Driver: " . DB::connection()->getDriverName() . "\n";
    echo "   Database: " . DB::connection()->getDatabaseName() . "\n";
} catch (Exception $e) {
    echo "❌ Database connection failed: " . $e->getMessage() . "\n";
    echo "\n🔧 Troubleshooting:\n";
    echo "1. Make sure PostgreSQL is running\n";
    echo "2. Check your .env database credentials\n";
    echo "3. Verify the database 'ecommerce_db' exists\n";
    echo "4. Run: createdb ecommerce_db\n\n";
    exit(1);
}

// Check if tables exist
echo "\n📋 Checking Database Tables...\n";
$tables = ['users', 'products', 'categories', 'orders', 'cart_items'];
foreach ($tables as $table) {
    try {
        $count = DB::table($table)->count();
        echo "✅ Table '{$table}': {$count} records\n";
    } catch (Exception $e) {
        echo "❌ Table '{$table}': Not found or error\n";
        echo "   Run: php artisan migrate:fresh --seed\n";
    }
}

// Check if admin user exists
echo "\n👤 Checking Admin User...\n";
try {
    $admin = DB::table('users')->where('email', 'admin@admin.com')->first();
    if ($admin) {
        echo "✅ Admin user exists: {$admin->email} (Role: {$admin->role})\n";
    } else {
        echo "❌ Admin user not found\n";
        echo "   Run: php artisan tinker --execute=\"User::create(['name' => 'Admin', 'email' => 'admin@admin.com', 'password' => bcrypt('password'), 'role' => 'admin']);\"\n";
    }
} catch (Exception $e) {
    echo "❌ Error checking admin user: " . $e->getMessage() . "\n";
}

// Check environment configuration
echo "\n⚙️  Environment Configuration...\n";
$config = [
    'APP_URL' => env('APP_URL'),
    'DB_CONNECTION' => env('DB_CONNECTION'),
    'DB_DATABASE' => env('DB_DATABASE'),
    'FRONTEND_URL' => env('FRONTEND_URL'),
];

foreach ($config as $key => $value) {
    echo "   {$key}: " . ($value ?: 'Not set') . "\n";
}

echo "\n🚀 Next Steps:\n";
echo "1. If database issues: Run 'php artisan migrate:fresh --seed'\n";
echo "2. If no admin user: Create admin user with tinker command above\n";
echo "3. Start server: 'php artisan serve'\n";
echo "4. Test API: Visit http://localhost:8000/api/products\n";
echo "5. View API docs: http://localhost:8000/api/documentation\n";