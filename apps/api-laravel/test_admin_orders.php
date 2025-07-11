<?php

require_once __DIR__ . '/vendor/autoload.php';

$app = require_once __DIR__ . '/bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Http\Kernel::class);

// Create a mock request to test the admin orders endpoint
$request = Illuminate\Http\Request::create('/api/admin/orders', 'GET', [
    'limit' => 3
]);

// Set the app instance
$app->instance('request', $request);

// Get the admin user
$admin = App\Models\User::where('role', 'admin')->first();

if (!$admin) {
    echo "❌ No admin user found. Please run php artisan db:seed first.\n";
    exit;
}

// Simulate authentication
$request->setUserResolver(function () use ($admin) {
    return $admin;
});

// Get controller and test the method
$controller = new App\Http\Controllers\Admin\OrderController();

try {
    $response = $controller->index($request);
    $data = json_decode($response->getContent(), true);
    
    echo "✅ Admin Orders API Response:\n";
    echo "📊 Total Orders: " . $data['total'] . "\n";
    echo "📄 Orders in Response: " . count($data['orders']) . "\n";
    
    if (!empty($data['orders'])) {
        $firstOrder = $data['orders'][0];
        echo "\n🔍 First Order Data Structure:\n";
        echo "- ID: " . $firstOrder['id'] . "\n";
        echo "- Order Number: " . $firstOrder['order_number'] . "\n";
        echo "- Status: " . $firstOrder['status'] . "\n";
        echo "- Total: " . $firstOrder['total'] . "\n";
        echo "- Created At: " . $firstOrder['createdAt'] . "\n";
        echo "- Customer Name: " . $firstOrder['customerName'] . "\n";
        echo "- Customer Email: " . $firstOrder['customerEmail'] . "\n";
        echo "- Items Count: " . count($firstOrder['items']) . "\n";
        
        if (!empty($firstOrder['items'])) {
            echo "- First Item: " . $firstOrder['items'][0]['product_name'] . " (Qty: " . $firstOrder['items'][0]['quantity'] . ")\n";
        }
    }
    
    echo "\n✅ Data transformation successful! The React admin orders page should now display correctly.\n";
    
} catch (Exception $e) {
    echo "❌ Error: " . $e->getMessage() . "\n";
    echo "Stack trace: " . $e->getTraceAsString() . "\n";
}