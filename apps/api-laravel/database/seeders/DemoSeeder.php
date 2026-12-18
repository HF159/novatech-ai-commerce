<?php

namespace Database\Seeders;

use App\Models\Category;
use App\Models\Order;
use App\Models\OrderItem;
use App\Models\Product;
use App\Models\Review;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

/**
 * Demo data so the platform can be explored right after `make seed`:
 * categories, products, customers, 90 days of orders (for the BI dashboards) and reviews.
 *
 * Run with: php artisan db:seed --class=DemoSeeder
 */
class DemoSeeder extends Seeder
{
    public function run(): void
    {
        $this->call(AdminUserSeeder::class);

        $demoCustomer = User::firstOrCreate(
            ['email' => 'customer@novatech.demo'],
            [
                'name' => 'Demo Customer',
                'password' => Hash::make('password'),
                'phone' => '+1000000000',
                'role' => 'user',
                'email_verified_at' => now(),
            ]
        );
        $customers = User::factory()->count(12)->create()->push($demoCustomer);

        $categoryNames = ['Laptops', 'Smartphones', 'Audio', 'Wearables', 'Gaming', 'Accessories'];
        $products = collect();
        foreach ($categoryNames as $name) {
            $category = Category::firstOrCreate(
                ['slug' => Str::slug($name)],
                ['name' => $name, 'description' => "Browse our $name collection.", 'is_active' => true]
            );
            $products = $products->merge(
                Product::factory()->count(8)->create(['category_id' => $category->id, 'is_active' => true])
            );
        }

        $statuses = [
            Order::STATUS_DELIVERED, Order::STATUS_DELIVERED, Order::STATUS_SHIPPED,
            Order::STATUS_PROCESSING, Order::STATUS_PENDING, Order::STATUS_CANCELLED,
        ];
        for ($i = 0; $i < 60; $i++) {
            $createdAt = now()->subDays(rand(0, 90))->subMinutes(rand(0, 1440));
            $order = Order::factory()->create([
                'user_id' => $customers->random()->id,
                'status' => $statuses[array_rand($statuses)],
                'total_amount' => 0,
                'created_at' => $createdAt,
                'updated_at' => $createdAt,
            ]);

            $total = 0;
            foreach ($products->random(rand(1, 4)) as $product) {
                $qty = rand(1, 3);
                $price = $product->sale_price ?? $product->price;
                OrderItem::create([
                    'order_id' => $order->id,
                    'product_id' => $product->id,
                    'quantity' => $qty,
                    'price' => $price,
                    'total' => $qty * $price,
                ]);
                $total += $qty * $price;
            }
            $order->update(['total_amount' => round($total, 2)]);
        }

        foreach ($products->random(30) as $product) {
            Review::factory()->create([
                'user_id' => $customers->random()->id,
                'product_id' => $product->id,
                'is_approved' => true,
            ]);
        }

        $this->command->info('Demo data ready. Logins: admin@admin.com / password, customer@novatech.demo / password');
    }
}
