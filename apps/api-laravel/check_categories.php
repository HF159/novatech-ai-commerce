<?php

/**
 * Check Categories Database Script
 * This script checks what categories exist in the database
 */

require_once 'vendor/autoload.php';

use App\Models\Category;
use Illuminate\Database\Capsule\Manager as Capsule;

// Initialize Laravel bootstrap
$app = require_once 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

echo "=== CATEGORY DATABASE CHECK ===\n\n";

try {
    // Get all categories
    $categories = Category::all();
    
    echo "Total categories in database: " . $categories->count() . "\n\n";
    
    if ($categories->isEmpty()) {
        echo "❌ NO CATEGORIES FOUND!\n";
        echo "This explains why categories are not showing in the admin panel.\n\n";
        
        echo "SOLUTION: Run the database seeder to create categories:\n";
        echo "php artisan db:seed --class=SimpleCategorySeeder\n";
        echo "OR\n";
        echo "php artisan migrate:fresh --seed\n\n";
        
    } else {
        echo "Categories found:\n";
        echo "ID | Name | Slug | Active | Parent ID | Description\n";
        echo str_repeat("-", 80) . "\n";
        
        foreach ($categories as $category) {
            printf(
                "%-3d | %-15s | %-15s | %-6s | %-9s | %s\n",
                $category->id,
                $category->name,
                $category->slug,
                $category->is_active ? 'Yes' : 'No',
                $category->parent_id ?? 'None',
                substr($category->description ?? '', 0, 30)
            );
        }
        
        echo "\n";
        
        // Check for the expected categories
        $expectedCategories = ['Laptops', 'Gaming', 'Smartphones', 'Audio', 'Accessories'];
        $foundCategories = [];
        $missingCategories = [];
        
        foreach ($expectedCategories as $expectedName) {
            $found = $categories->firstWhere('name', $expectedName);
            if ($found) {
                $foundCategories[] = $expectedName;
            } else {
                $missingCategories[] = $expectedName;
            }
        }
        
        if (!empty($foundCategories)) {
            echo "✅ Found expected categories: " . implode(', ', $foundCategories) . "\n";
        }
        
        if (!empty($missingCategories)) {
            echo "❌ Missing expected categories: " . implode(', ', $missingCategories) . "\n";
            echo "These categories should be created by SimpleCategorySeeder.\n";
        }
        
        // Check active categories
        $activeCategories = $categories->where('is_active', true);
        echo "\nActive categories: " . $activeCategories->count() . "\n";
        
        if ($activeCategories->count() === 0) {
            echo "❌ NO ACTIVE CATEGORIES! All categories are disabled.\n";
        }
    }
    
} catch (Exception $e) {
    echo "❌ Error checking categories: " . $e->getMessage() . "\n";
    echo "Make sure the database is properly configured and migrated.\n";
}

echo "\n=== DATABASE CONNECTION INFO ===\n";
try {
    $config = config('database.default');
    $connection = config("database.connections.$config");
    
    echo "Default connection: $config\n";
    echo "Database: " . ($connection['database'] ?? 'N/A') . "\n";
    echo "Host: " . ($connection['host'] ?? 'N/A') . "\n";
    echo "Driver: " . ($connection['driver'] ?? 'N/A') . "\n";
    
} catch (Exception $e) {
    echo "Could not get database config: " . $e->getMessage() . "\n";
}

echo "\n=== RECOMMENDATIONS ===\n";
echo "1. If no categories exist, run: php artisan db:seed --class=SimpleCategorySeeder\n";
echo "2. If wrong categories exist, run: php artisan migrate:fresh --seed\n";
echo "3. Check that the SimpleCategorySeeder is being used in DatabaseSeeder\n";
echo "4. Verify the categories are active (is_active = true)\n";
echo "5. Check Laravel logs for any seeder errors\n";

echo "\n=== END CHECK ===\n";