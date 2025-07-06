<?php
/**
 * Simple Category Database Check
 * This script provides basic database connectivity and seeding instructions
 * without requiring Laravel ORM to be fully initialized
 */

echo "=== SIMPLE CATEGORY DATABASE CHECK ===\n\n";

// Check if we're in the right directory
if (!file_exists('artisan')) {
    echo "❌ Error: Not in Laravel project root directory\n";
    echo "Please run this script from the Laravel project root where 'artisan' file exists\n";
    exit(1);
}

// Check basic configuration
echo "1. CHECKING BASIC CONFIGURATION\n";
echo "================================\n";

// Check .env file
if (file_exists('.env')) {
    echo "✅ .env file exists\n";
    $envContent = file_get_contents('.env');
    
    // Extract database configuration
    if (preg_match('/DB_CONNECTION=(.+)/', $envContent, $matches)) {
        $dbConnection = trim($matches[1]);
        echo "✅ Database connection: $dbConnection\n";
    } else {
        echo "❌ DB_CONNECTION not found in .env\n";
    }
    
    if (preg_match('/DB_DATABASE=(.+)/', $envContent, $matches)) {
        $dbDatabase = trim($matches[1]);
        echo "✅ Database name: $dbDatabase\n";
    } else {
        echo "❌ DB_DATABASE not found in .env\n";
    }
} else {
    echo "❌ .env file not found\n";
    echo "   Copy .env.example to .env and configure database settings\n";
}

// Check if vendor directory exists
if (is_dir('vendor')) {
    echo "✅ Vendor directory exists (Composer dependencies installed)\n";
} else {
    echo "❌ Vendor directory missing\n";
    echo "   Run: composer install\n";
}

// Check if migration files exist
echo "\n2. CHECKING MIGRATION FILES\n";
echo "============================\n";

$migrationFiles = [
    'database/migrations/2024_01_01_000001_create_categories_table.php',
    'database/migrations/2024_01_01_000002_create_products_table.php'
];

foreach ($migrationFiles as $file) {
    if (file_exists($file)) {
        echo "✅ $file exists\n";
    } else {
        echo "❌ $file missing\n";
    }
}

// Check seeder files
echo "\n3. CHECKING SEEDER FILES\n";
echo "=========================\n";

$seederFiles = [
    'database/seeders/DatabaseSeeder.php',
    'database/seeders/SimpleCategorySeeder.php',
    'database/seeders/CategorySeeder.php'
];

foreach ($seederFiles as $file) {
    if (file_exists($file)) {
        echo "✅ $file exists\n";
        
        // Check SimpleCategorySeeder content
        if (basename($file) === 'SimpleCategorySeeder.php') {
            $content = file_get_contents($file);
            if (strpos($content, 'Laptops') !== false && 
                strpos($content, 'Gaming') !== false && 
                strpos($content, 'Smartphones') !== false) {
                echo "   ✅ Contains expected categories (Laptops, Gaming, Smartphones, etc.)\n";
            } else {
                echo "   ❌ Missing expected categories\n";
            }
        }
    } else {
        echo "❌ $file missing\n";
    }
}

// Check which seeder is active in DatabaseSeeder
if (file_exists('database/seeders/DatabaseSeeder.php')) {
    $dbSeederContent = file_get_contents('database/seeders/DatabaseSeeder.php');
    if (strpos($dbSeederContent, 'SimpleCategorySeeder::class') !== false) {
        echo "✅ DatabaseSeeder is configured to use SimpleCategorySeeder\n";
    } else if (strpos($dbSeederContent, 'CategorySeeder::class') !== false) {
        echo "⚠️  DatabaseSeeder is using CategorySeeder (not SimpleCategorySeeder)\n";
        echo "   This may create different categories than expected\n";
    } else {
        echo "❌ No category seeder found in DatabaseSeeder\n";
    }
}

echo "\n4. COMMAND INSTRUCTIONS\n";
echo "========================\n";
echo "To fix the categories issue, run these commands:\n\n";

echo "Step 1: Check if database is connected and migrations are run\n";
echo "   php artisan migrate:status\n\n";

echo "Step 2: If migrations are not run, run them:\n";
echo "   php artisan migrate\n\n";

echo "Step 3: Seed the database with categories:\n";
echo "   php artisan db:seed --class=SimpleCategorySeeder\n\n";

echo "Step 4: Or reset everything and start fresh:\n";
echo "   php artisan migrate:fresh --seed\n\n";

echo "Step 5: Check the results:\n";
echo "   php artisan tinker\n";
echo "   >>> App\\Models\\Category::all()->pluck('name')\n";
echo "   >>> exit\n\n";

echo "5. TROUBLESHOOTING\n";
echo "==================\n";
echo "If you get database connection errors:\n";
echo "- Check PostgreSQL is running: sudo systemctl status postgresql\n";
echo "- Check database exists: psql -U postgres -l\n";
echo "- Create database if needed: createdb -U postgres ecommerce_db\n";
echo "- Verify .env database credentials\n\n";

echo "If you get permission errors:\n";
echo "- Check database user has create/drop permissions\n";
echo "- Or switch to SQLite for testing:\n";
echo "  DB_CONNECTION=sqlite\n";
echo "  DB_DATABASE=/absolute/path/to/storage/database.sqlite\n\n";

echo "6. EXPECTED CATEGORIES\n";
echo "======================\n";
echo "After running the seeder, you should have these categories:\n";
$expectedCategories = [
    '1 - Laptops',
    '2 - Smartphones', 
    '3 - Gaming',
    '4 - Audio',
    '5 - Accessories'
];

foreach ($expectedCategories as $category) {
    echo "   $category\n";
}

echo "\nEach category should have:\n";
echo "- is_active = true\n";
echo "- parent_id = null\n";
echo "- Proper slug (e.g., 'laptops', 'gaming')\n";
echo "- Description and image URL\n";
echo "- Associated products (5 manual + 15-25 factory generated)\n\n";

echo "=== CHECK COMPLETE ===\n";
echo "If all files exist and commands run successfully, categories should appear in admin panel.\n";
?>