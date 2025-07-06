<?php

/**
 * Database Connection Diagnostic Script
 */

echo "=== DATABASE CONNECTION DIAGNOSTIC ===\n\n";

// Check .env file
echo "1. Checking .env configuration...\n";
if (!file_exists('.env')) {
    echo "   ❌ .env file not found\n";
    echo "   🔧 Copy .env.example to .env first\n\n";
    exit(1);
}

$envContent = file_get_contents('.env');
$dbLines = array_filter(explode("\n", $envContent), function($line) {
    return strpos($line, 'DB_') === 0;
});

echo "   Current database configuration:\n";
foreach ($dbLines as $line) {
    echo "   " . trim($line) . "\n";
}
echo "\n";

// Test basic PHP PDO extensions
echo "2. Checking PHP database extensions...\n";
$extensions = ['pdo', 'pdo_pgsql', 'pdo_sqlite'];
foreach ($extensions as $ext) {
    if (extension_loaded($ext)) {
        echo "   ✅ {$ext}\n";
    } else {
        echo "   ❌ {$ext} (missing)\n";
    }
}
echo "\n";

// Test Laravel bootstrap
echo "3. Testing Laravel bootstrap...\n";
try {
    require_once __DIR__ . '/vendor/autoload.php';
    $app = require_once __DIR__ . '/bootstrap/app.php';
    $kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
    $kernel->bootstrap();
    echo "   ✅ Laravel bootstrap successful\n\n";
} catch (Exception $e) {
    echo "   ❌ Laravel bootstrap failed: " . $e->getMessage() . "\n\n";
    exit(1);
}

// Test database connection
echo "4. Testing database connection...\n";
try {
    $pdo = DB::connection()->getPdo();
    echo "   ✅ Database connection successful\n";
    
    $dbType = DB::connection()->getDriverName();
    echo "   📊 Database type: {$dbType}\n";
    
    if ($dbType === 'pgsql') {
        $version = DB::select('SELECT version()')[0]->version;
        echo "   📊 PostgreSQL version: " . substr($version, 0, 50) . "...\n";
    } elseif ($dbType === 'sqlite') {
        $version = DB::select('SELECT sqlite_version() as version')[0]->version;
        echo "   📊 SQLite version: {$version}\n";
    }
    
} catch (Exception $e) {
    echo "   ❌ Database connection failed\n";
    echo "   💥 Error: " . $e->getMessage() . "\n";
    
    echo "\n   🔧 TROUBLESHOOTING STEPS:\n";
    
    if (strpos($e->getMessage(), 'Connection refused') !== false) {
        echo "   • PostgreSQL server is not running\n";
        echo "   • Start PostgreSQL service\n";
        echo "   • Check if port 5432 is available\n";
    } elseif (strpos($e->getMessage(), 'database') !== false && strpos($e->getMessage(), 'does not exist') !== false) {
        echo "   • Database 'ecommerce_db' doesn't exist\n";
        echo "   • Create database in pgAdmin: ecommerce_db\n";
        echo "   • Or switch to SQLite: run setup-sqlite.bat\n";
    } elseif (strpos($e->getMessage(), 'authentication') !== false) {
        echo "   • Wrong PostgreSQL username/password\n";
        echo "   • Check credentials in .env file\n";
        echo "   • Verify PostgreSQL user permissions\n";
    } else {
        echo "   • General connection issue\n";
        echo "   • Try switching to SQLite: run setup-sqlite.bat\n";
    }
    
    echo "\n   🔄 QUICK FIXES:\n";
    echo "   1. Switch to SQLite: run setup-sqlite.bat\n";
    echo "   2. Fix PostgreSQL: run fix-database-connection.bat\n";
    echo "   3. Check PostgreSQL service status\n";
    echo "\n";
    exit(1);
}

// Test table creation capability
echo "\n5. Testing table operations...\n";
try {
    $tables = DB::select("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'");
    echo "   ✅ Can query database schema\n";
    echo "   📊 Existing tables: " . count($tables) . "\n";
    
    if (count($tables) === 0) {
        echo "   ⚠️  No tables found - need to run migrations\n";
        echo "   🔧 Run: php artisan migrate:fresh --seed\n";
    }
    
} catch (Exception $e) {
    echo "   ❌ Cannot query database: " . $e->getMessage() . "\n";
}

echo "\n" . str_repeat("=", 50) . "\n";
echo "🎯 SUMMARY & RECOMMENDATIONS\n";
echo str_repeat("=", 50) . "\n";

if (isset($pdo)) {
    echo "✅ Database connection is working!\n";
    echo "✅ You can proceed with Laravel setup\n\n";
    echo "Next steps:\n";
    echo "1. Run migrations: php artisan migrate:fresh\n";
    echo "2. Seed data: php artisan db:seed --class=SimpleCategorySeeder\n";
    echo "3. Create admin: php artisan db:seed --class=UserSeeder\n";
    echo "4. Start server: composer run dev\n";
} else {
    echo "❌ Database connection issues detected\n\n";
    echo "RECOMMENDED SOLUTIONS:\n";
    echo "1. 🔄 Switch to SQLite (easiest): run setup-sqlite.bat\n";
    echo "2. 🔧 Fix PostgreSQL: run fix-database-connection.bat\n";
    echo "3. 📖 Check database server status\n";
}

echo "\n=== Diagnostic Complete ===\n";
?>