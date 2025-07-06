<?php

/**
 * Quick Category Seeding Script
 * Creates the essential categories needed by the React frontend
 */

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

echo "=== QUICK CATEGORY SEEDING ===\n\n";

try {
    // Check current state
    echo "1. Checking current categories...\n";
    $currentCount = DB::table('categories')->count();
    echo "   Current categories: {$currentCount}\n\n";
    
    if ($currentCount > 0) {
        echo "   Categories already exist:\n";
        $existing = DB::table('categories')->get(['id', 'name', 'is_active']);
        foreach ($existing as $cat) {
            $status = $cat->is_active ? '✅' : '❌';
            echo "   {$status} {$cat->name} (ID: {$cat->id})\n";
        }
        echo "\n";
    }
    
    // Create categories if they don't exist
    echo "2. Creating essential categories...\n";
    
    $essentialCategories = [
        ['id' => 1, 'name' => 'Laptops', 'slug' => 'laptops'],
        ['id' => 2, 'name' => 'Smartphones', 'slug' => 'smartphones'],
        ['id' => 3, 'name' => 'Gaming', 'slug' => 'gaming'],
        ['id' => 4, 'name' => 'Audio', 'slug' => 'audio'],
        ['id' => 5, 'name' => 'Accessories', 'slug' => 'accessories']
    ];
    
    $created = 0;
    $updated = 0;
    
    foreach ($essentialCategories as $categoryData) {
        $exists = DB::table('categories')->where('id', $categoryData['id'])->exists();
        
        if (!$exists) {
            DB::table('categories')->insert([
                'id' => $categoryData['id'],
                'name' => $categoryData['name'],
                'slug' => $categoryData['slug'],
                'description' => $categoryData['name'] . ' products and accessories',
                'image' => 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=300',
                'parent_id' => null,
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now()
            ]);
            echo "   ✅ Created: {$categoryData['name']}\n";
            $created++;
        } else {
            // Update to ensure it's active
            DB::table('categories')->where('id', $categoryData['id'])->update([
                'is_active' => true,
                'updated_at' => now()
            ]);
            echo "   🔄 Updated: {$categoryData['name']}\n";
            $updated++;
        }
    }
    
    echo "\n   📊 Summary: {$created} created, {$updated} updated\n\n";
    
    // Verify final state
    echo "3. Verifying categories...\n";
    $finalCount = DB::table('categories')->count();
    $activeCount = DB::table('categories')->where('is_active', true)->count();
    
    echo "   📊 Total categories: {$finalCount}\n";
    echo "   📊 Active categories: {$activeCount}\n\n";
    
    // Test API endpoint
    echo "4. Testing API endpoint...\n";
    try {
        $response = file_get_contents('http://localhost:8000/api/categories');
        $apiData = json_decode($response, true);
        
        if ($apiData && is_array($apiData)) {
            echo "   ✅ API working: " . count($apiData) . " categories returned\n";
            foreach (array_slice($apiData, 0, 3) as $cat) {
                echo "   - {$cat['name']}\n";
            }
        } else {
            echo "   ⚠️  API returned invalid data\n";
        }
    } catch (Exception $e) {
        echo "   ⚠️  Could not test API (server may not be running)\n";
        echo "   💡 Start server with: composer run dev\n";
    }
    
    echo "\n" . str_repeat("=", 50) . "\n";
    echo "🎉 SEEDING COMPLETE!\n";
    echo str_repeat("=", 50) . "\n";
    echo "✅ Categories are ready\n";
    echo "✅ React frontend should now work\n";
    echo "✅ Gaming, Laptops, etc. will be available\n\n";
    echo "Next steps:\n";
    echo "1. Refresh your React app\n";
    echo "2. Check categories in product filters\n";
    echo "3. Admin panel should show categories\n";
    
} catch (Exception $e) {
    echo "💥 Error: " . $e->getMessage() . "\n";
    echo "📍 " . $e->getFile() . ":" . $e->getLine() . "\n";
}

echo "\n=== Seeding Complete ===\n";
?>