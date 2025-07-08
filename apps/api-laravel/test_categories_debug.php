<?php
/**
 * Debug Categories Endpoint
 * Quick test to identify the categories endpoint issue
 */

require_once 'vendor/autoload.php';

// Get the application instance
$app = require_once 'bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Http\Kernel::class);

// Create a test request
$request = Illuminate\Http\Request::create('/api/admin/products/categories', 'GET');
$request->headers->set('Accept', 'application/json');
$request->headers->set('Content-Type', 'application/json');

try {
    // Get admin user and create token
    $admin = App\Models\User::where('email', 'admin@admin.com')->first();
    if (!$admin) {
        echo "❌ Admin user not found\n";
        exit(1);
    }
    
    $token = $admin->createToken('test')->plainTextToken;
    $request->headers->set('Authorization', 'Bearer ' . $token);
    
    echo "🔍 Testing Categories Endpoint Debug\n";
    echo "=====================================\n\n";
    
    // First, check if categories exist in database
    $categoryCount = App\Models\Category::count();
    echo "📊 Total categories in database: {$categoryCount}\n";
    
    $activeCategories = App\Models\Category::where('is_active', true)->count();
    echo "📊 Active categories in database: {$activeCategories}\n\n";
    
    if ($categoryCount == 0) {
        echo "⚠️  No categories found in database. Running seeder...\n";
        Artisan::call('db:seed', ['--class' => 'CategorySeeder']);
        echo "✅ Categories seeded\n";
        
        $categoryCount = App\Models\Category::count();
        echo "📊 Categories after seeding: {$categoryCount}\n\n";
    }
    
    // Test the actual endpoint
    echo "🧪 Testing the categories endpoint:\n";
    $response = $kernel->handle($request);
    
    echo "📋 Response Status: " . $response->getStatusCode() . "\n";
    echo "📋 Response Headers: " . json_encode($response->headers->all()) . "\n";
    echo "📋 Response Body: " . $response->getContent() . "\n\n";
    
    if ($response->getStatusCode() === 500) {
        echo "❌ 500 Error detected. Checking logs...\n";
        
        // Check latest log entries
        $logFile = storage_path('logs/laravel.log');
        if (file_exists($logFile)) {
            $logLines = file($logFile);
            $recentLines = array_slice($logLines, -20);
            echo "📄 Recent log entries:\n";
            foreach ($recentLines as $line) {
                if (strpos($line, 'ERROR') !== false) {
                    echo $line;
                }
            }
        }
    }
    
    echo "\n✅ Debug test completed\n";
    
} catch (Exception $e) {
    echo "❌ Exception occurred: " . $e->getMessage() . "\n";
    echo "📍 File: " . $e->getFile() . " Line: " . $e->getLine() . "\n";
    echo "📋 Stack trace:\n" . $e->getTraceAsString() . "\n";
}