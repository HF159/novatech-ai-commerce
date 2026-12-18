<?php
// Script to run the new migration
// Run this with: php run_migration.php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\\Contracts\\Http\\Kernel');
    $kernel->bootstrap();
    
    // Run migrations
    echo "Running migrations...\n";
    
    // Check if the migration exists
    $migrationPath = database_path('migrations/2025_01_16_000001_add_coupon_discount_fields_to_orders_table.php');
    if (file_exists($migrationPath)) {
        echo "✅ Migration file exists: $migrationPath\n";
    } else {
        echo "❌ Migration file not found: $migrationPath\n";
        exit(1);
    }
    
    // Run the migration
    $exitCode = Artisan::call('migrate', [
        '--force' => true,
        '--path' => 'database/migrations/2025_01_16_000001_add_coupon_discount_fields_to_orders_table.php'
    ]);
    
    if ($exitCode === 0) {
        echo "✅ Migration ran successfully\n";
    } else {
        echo "❌ Migration failed with exit code: $exitCode\n";
    }
    
    // Check the orders table structure
    $columns = Schema::getColumnListing('orders');
    echo "Orders table columns: " . implode(', ', $columns) . "\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace:\n" . $e->getTraceAsString() . "\n";
}