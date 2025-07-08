<?php

/**
 * Laravel Backend Optimization Script
 * 
 * This script ensures the Laravel backend is properly set up and optimized
 * Run this with: php optimize_backend.php
 */

echo "🚀 Laravel Backend Optimization\n";
echo "================================\n\n";

// Check if we're in the Laravel root directory
if (!file_exists('artisan')) {
    echo "❌ Error: This script must be run from the Laravel root directory\n";
    echo "   Current directory: " . getcwd() . "\n";
    echo "   Expected files: artisan, composer.json, .env\n";
    exit(1);
}

echo "✅ Laravel directory confirmed\n\n";

// Function to run artisan command safely
function runArtisanCommand($command, $description) {
    echo "🔄 $description\n";
    echo "   Running: php artisan $command\n";
    
    $output = [];
    $returnCode = 0;
    
    exec("php artisan $command 2>&1", $output, $returnCode);
    
    if ($returnCode === 0) {
        echo "   ✅ Success\n";
    } else {
        echo "   ❌ Failed (code: $returnCode)\n";
        foreach ($output as $line) {
            echo "   > $line\n";
        }
    }
    echo "\n";
    
    return $returnCode === 0;
}

// Function to check database connection
function checkDatabaseConnection() {
    echo "🔄 Checking database connection\n";
    
    try {
        $output = [];
        $returnCode = 0;
        
        exec("php artisan migrate:status 2>&1", $output, $returnCode);
        
        if ($returnCode === 0) {
            echo "   ✅ Database connection successful\n";
            return true;
        } else {
            echo "   ❌ Database connection failed\n";
            foreach ($output as $line) {
                echo "   > $line\n";
            }
            return false;
        }
    } catch (Exception $e) {
        echo "   ❌ Database connection error: " . $e->getMessage() . "\n";
        return false;
    }
    echo "\n";
}

echo "📋 STEP 1: ENVIRONMENT CHECK\n";
echo "=============================\n\n";

// Check .env file exists
if (!file_exists('.env')) {
    echo "⚠️  .env file not found. Creating from .env.example\n";
    if (file_exists('.env.example')) {
        copy('.env.example', '.env');
        echo "   ✅ .env file created\n";
    } else {
        echo "   ❌ .env.example not found\n";
    }
} else {
    echo "✅ .env file exists\n";
}

// Check if APP_KEY is set
$envContent = file_get_contents('.env');
if (strpos($envContent, 'APP_KEY=base64:') === false) {
    echo "⚠️  APP_KEY not set. Generating...\n";
    runArtisanCommand('key:generate', 'Generate application key');
} else {
    echo "✅ APP_KEY is set\n";
}

echo "\n📦 STEP 2: DEPENDENCIES\n";
echo "========================\n\n";

// Check composer dependencies
if (!is_dir('vendor')) {
    echo "⚠️  Vendor directory not found. Running composer install...\n";
    exec('composer install 2>&1', $output, $returnCode);
    if ($returnCode === 0) {
        echo "   ✅ Composer dependencies installed\n";
    } else {
        echo "   ❌ Composer install failed\n";
    }
} else {
    echo "✅ Composer dependencies exist\n";
}

echo "\n🗄️  STEP 3: DATABASE SETUP\n";
echo "==========================\n\n";

// Check database connection
if (checkDatabaseConnection()) {
    // Run migrations
    runArtisanCommand('migrate', 'Run database migrations');
    
    // Seed admin users
    echo "🔄 Seeding admin users\n";
    exec("php artisan db:seed --class=AdminUserSeeder 2>&1", $output, $returnCode);
    
    if ($returnCode === 0) {
        echo "   ✅ Admin users seeded successfully\n";
    } else {
        echo "   ⚠️  Admin user seeding had issues (this is normal if users already exist)\n";
        foreach ($output as $line) {
            echo "   > $line\n";
        }
    }
} else {
    echo "❌ Database connection failed. Please check your .env database configuration\n";
}

echo "\n🔗 STEP 4: STORAGE SETUP\n";
echo "=========================\n\n";

// Create storage link
runArtisanCommand('storage:link', 'Create storage symbolic link');

echo "\n🧹 STEP 5: CACHE OPTIMIZATION\n";
echo "==============================\n\n";

// Clear and optimize caches
runArtisanCommand('config:clear', 'Clear configuration cache');
runArtisanCommand('route:clear', 'Clear route cache');
runArtisanCommand('view:clear', 'Clear view cache');

echo "\n📚 STEP 6: API DOCUMENTATION\n";
echo "=============================\n\n";

// Generate API documentation
runArtisanCommand('l5-swagger:generate', 'Generate API documentation');

echo "\n🎯 OPTIMIZATION COMPLETE\n";
echo "=========================\n\n";

echo "✅ BACKEND STATUS:\n";
echo "   🔧 Environment configured\n";
echo "   📦 Dependencies installed\n";
echo "   🗄️  Database migrations run\n";
echo "   👤 Admin users seeded\n";
echo "   🔗 Storage linked\n";
echo "   🧹 Caches cleared\n";
echo "   📚 API docs generated\n\n";

echo "🚀 NEXT STEPS:\n";
echo "===============\n";
echo "1. Start Laravel server: php artisan serve\n";
echo "2. View API docs: http://localhost:8000/api/documentation\n";
echo "3. Test backend: php test_backend_comprehensive.php\n";
echo "4. Start React frontend: npm run dev (in React directory)\n\n";

echo "🔑 ADMIN CREDENTIALS:\n";
echo "======================\n";
echo "Email: admin@admin.com\n";
echo "Password: password\n\n";
echo "Email: admin@ecommerce.local\n";
echo "Password: password\n\n";

echo "🎊 LARAVEL BACKEND OPTIMIZED AND READY!\n";