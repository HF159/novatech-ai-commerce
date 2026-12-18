<?php

require_once 'vendor/autoload.php';

try {
    $app = require_once 'bootstrap/app.php';
    $kernel = $app->make('Illuminate\Contracts\Http\Kernel');
    $kernel->bootstrap();
    
    echo "Checking database schema...\n";
    
    // Check orders table schema
    $connection = DB::connection();
    $pdo = $connection->getPdo();
    
    // Get table constraints
    $query = "SELECT 
        conname as constraint_name,
        contype as constraint_type,
        pg_get_constraintdef(oid) as constraint_definition
    FROM pg_constraint 
    WHERE conrelid = 'orders'::regclass 
    AND contype = 'c'";
    
    $stmt = $pdo->prepare($query);
    $stmt->execute();
    $constraints = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    echo "Check constraints on orders table:\n";
    foreach ($constraints as $constraint) {
        echo "  - {$constraint['constraint_name']}: {$constraint['constraint_definition']}\n";
    }
    
    // Check if payment_status has enum constraint
    $query = "SELECT column_name, data_type, column_default, is_nullable 
              FROM information_schema.columns 
              WHERE table_name = 'orders' 
              AND column_name IN ('payment_status', 'payment_method')";
    
    $stmt = $pdo->prepare($query);
    $stmt->execute();
    $columns = $stmt->fetchAll(PDO::FETCH_ASSOC);
    
    echo "\nPayment columns:\n";
    foreach ($columns as $column) {
        echo "  - {$column['column_name']}: {$column['data_type']} (default: {$column['column_default']}, nullable: {$column['is_nullable']})\n";
    }
    
} catch (Exception $e) {
    echo "Error: " . $e->getMessage() . "\n";
}