<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use App\Models\User;
use App\Models\Product;
use App\Models\CartItem;
use App\Models\Order;
use App\Models\OrderItem;

class DebugOrderCreation extends Command
{
    protected $signature = 'debug:order-creation';
    protected $description = 'Debug order creation process';

    public function handle()
    {
        try {
            $this->info('🔍 Testing order creation process...');
            
            // Get a test user
            $user = User::where('role', 'user')->first();
            if (!$user) {
                $this->error('❌ No user found');
                return;
            }
            $this->info("✅ User found: {$user->name} (ID: {$user->id})");
            
            // Get a test product
            $product = Product::where('is_active', true)->first();
            if (!$product) {
                $this->error('❌ No active product found');
                return;
            }
            $this->info("✅ Product found: {$product->name} (ID: {$product->id})");
            
            // Create or update a test cart item
            $cartItem = CartItem::updateOrCreate(
                [
                    'user_id' => $user->id,
                    'product_id' => $product->id,
                ],
                [
                    'quantity' => 1,
                ]
            );
            $this->info("✅ Cart item created/updated: {$cartItem->id}");
            
            // Test cart item retrieval
            $cartItems = CartItem::with(['product'])
                                ->forUser($user->id)
                                ->withActiveProducts()
                                ->get();
            
            $this->info("✅ Cart items retrieved: " . $cartItems->count());
            
            if ($cartItems->isEmpty()) {
                $this->error('❌ No cart items found');
                return;
            }
            
            // Calculate total
            $totalAmount = 0;
            foreach ($cartItems as $item) {
                $price = $item->product->effective_price;
                $total = $item->quantity * $price;
                $totalAmount += $total;
                $this->info("✅ Item: {$item->product->name} x{$item->quantity} = \${$total}");
            }
            
            $this->info("✅ Total amount: \${$totalAmount}");
            
            // Test order creation
            $order = Order::create([
                'user_id' => $user->id,
                'status' => Order::STATUS_PENDING,
                'total_amount' => $totalAmount,
                'shipping_address' => [
                    'name' => $user->name,
                    'address_line_1' => '123 Test Street',
                    'city' => 'Test City',
                    'state' => 'Test State',
                    'postal_code' => '12345',
                    'country' => 'USA',
                    'phone' => $user->phone ?? '+1-555-0000',
                ],
                'payment_method' => 'cash_on_delivery',
                'payment_status' => 'pending',
                'notes' => 'Test order',
            ]);
            
            $this->info("✅ Order created: {$order->id} - {$order->order_number}");
            
            // Create order items
            foreach ($cartItems as $cartItem) {
                $orderItem = OrderItem::create([
                    'order_id' => $order->id,
                    'product_id' => $cartItem->product_id,
                    'quantity' => $cartItem->quantity,
                    'price' => $cartItem->product->effective_price,
                    'total' => $cartItem->quantity * $cartItem->product->effective_price,
                ]);
                
                $this->info("✅ Order item created: {$orderItem->id}");
            }
            
            // Clean up
            $cartItem->delete();
            $order->orderItems()->delete();
            $order->delete();
            
            $this->info('✅ Test completed successfully!');
            
        } catch (\Exception $e) {
            $this->error("❌ Error: " . $e->getMessage());
            $this->error("Stack trace: " . $e->getTraceAsString());
        }
    }
}