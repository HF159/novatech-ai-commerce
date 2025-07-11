<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use App\Models\User;
use App\Models\Category;
use App\Models\Product;
use App\Models\Order;
use App\Models\OrderItem;
use App\Models\Review;
use App\Models\CartItem;
use App\Models\Wishlist;
use Carbon\Carbon;

class SimpleDataSeeder extends Seeder
{
    public function run(): void
    {
        $this->command->info('🚀 Starting simple data seeding...');
        
        // Clear existing data (PostgreSQL compatible)
        DB::statement('TRUNCATE TABLE wishlists CASCADE');
        DB::statement('TRUNCATE TABLE cart_items CASCADE');
        DB::statement('TRUNCATE TABLE reviews CASCADE');
        DB::statement('TRUNCATE TABLE order_items CASCADE');
        DB::statement('TRUNCATE TABLE orders CASCADE');
        DB::statement('TRUNCATE TABLE products CASCADE');
        DB::statement('TRUNCATE TABLE categories CASCADE');
        DB::statement('TRUNCATE TABLE users CASCADE');
        
        $this->seedUsers();
        $this->seedCategories();
        $this->seedProducts();
        $this->seedOrders();
        $this->seedReviews();
        $this->seedCartItems();
        $this->seedWishlists();
        
        $this->command->info('✅ Simple data seeding completed successfully!');
    }
    
    private function seedUsers(): void
    {
        $this->command->info('👥 Seeding users...');
        
        // Admin users
        User::create([
            'name' => 'Admin User',
            'firstName' => 'Admin',
            'lastName' => 'User',
            'email' => 'admin@admin.com',
            'password' => Hash::make('password'),
            'role' => 'admin',
            'email_verified_at' => now(),
            'phone' => '+1-555-0101',
            'created_at' => Carbon::now()->subMonths(6),
        ]);
        
        User::create([
            'name' => 'John Admin',
            'firstName' => 'John',
            'lastName' => 'Admin',
            'email' => 'john@admin.com',
            'password' => Hash::make('password'),
            'role' => 'admin',
            'email_verified_at' => now(),
            'phone' => '+1-555-0102',
            'created_at' => Carbon::now()->subMonths(5),
        ]);
        
        // Regular customers
        $customers = [
            ['name' => 'Sarah Johnson', 'firstName' => 'Sarah', 'lastName' => 'Johnson', 'email' => 'sarah.johnson@email.com', 'phone' => '+1-555-0201'],
            ['name' => 'Michael Chen', 'firstName' => 'Michael', 'lastName' => 'Chen', 'email' => 'michael.chen@email.com', 'phone' => '+1-555-0202'],
            ['name' => 'Emily Rodriguez', 'firstName' => 'Emily', 'lastName' => 'Rodriguez', 'email' => 'emily.rodriguez@email.com', 'phone' => '+1-555-0203'],
            ['name' => 'David Kim', 'firstName' => 'David', 'lastName' => 'Kim', 'email' => 'david.kim@email.com', 'phone' => '+1-555-0204'],
            ['name' => 'Lisa Williams', 'firstName' => 'Lisa', 'lastName' => 'Williams', 'email' => 'lisa.williams@email.com', 'phone' => '+1-555-0205'],
            ['name' => 'James Brown', 'firstName' => 'James', 'lastName' => 'Brown', 'email' => 'james.brown@email.com', 'phone' => '+1-555-0206'],
            ['name' => 'Amanda Davis', 'firstName' => 'Amanda', 'lastName' => 'Davis', 'email' => 'amanda.davis@email.com', 'phone' => '+1-555-0207'],
            ['name' => 'Robert Wilson', 'firstName' => 'Robert', 'lastName' => 'Wilson', 'email' => 'robert.wilson@email.com', 'phone' => '+1-555-0208'],
        ];
        
        foreach ($customers as $customer) {
            User::create(array_merge($customer, [
                'password' => Hash::make('password'),
                'role' => 'user',
                'email_verified_at' => now(),
                'created_at' => Carbon::now()->subDays(rand(1, 30)),
            ]));
        }
        
        $this->command->info('✅ Users seeded successfully');
    }
    
    private function seedCategories(): void
    {
        $this->command->info('📂 Seeding categories...');
        
        $categories = [
            ['name' => 'Electronics', 'slug' => 'electronics', 'description' => 'Latest electronics and gadgets', 'is_active' => true],
            ['name' => 'Laptops', 'slug' => 'laptops', 'description' => 'High-performance laptops and notebooks', 'is_active' => true],
            ['name' => 'Smartphones', 'slug' => 'smartphones', 'description' => 'Latest smartphones and mobile devices', 'is_active' => true],
            ['name' => 'Gaming', 'slug' => 'gaming', 'description' => 'Gaming consoles, accessories, and peripherals', 'is_active' => true],
            ['name' => 'Audio', 'slug' => 'audio', 'description' => 'Headphones, speakers, and audio equipment', 'is_active' => true],
            ['name' => 'Accessories', 'slug' => 'accessories', 'description' => 'Tech accessories and peripherals', 'is_active' => true],
        ];
        
        foreach ($categories as $category) {
            Category::create($category);
        }
        
        $this->command->info('✅ Categories seeded successfully');
    }
    
    private function seedProducts(): void
    {
        $this->command->info('📦 Seeding products...');
        
        // Get category IDs dynamically
        $electronics = Category::where('slug', 'electronics')->first();
        $laptops = Category::where('slug', 'laptops')->first();
        $smartphones = Category::where('slug', 'smartphones')->first();
        $gaming = Category::where('slug', 'gaming')->first();
        $audio = Category::where('slug', 'audio')->first();
        $accessories = Category::where('slug', 'accessories')->first();
        
        $products = [
            [
                'name' => 'MacBook Pro 16-inch M3',
                'slug' => 'macbook-pro-16-m3',
                'description' => 'Apple MacBook Pro 16-inch with M3 chip, 32GB RAM, 1TB SSD. Perfect for professionals and creative work.',
                'short_description' => 'Latest MacBook Pro with M3 chip and 32GB RAM',
                'price' => 2499.99,
                'sale_price' => 2299.99,
                'sku' => 'MBP16-M3-32-1TB',
                'stock_quantity' => 15,
                'category_id' => $laptops->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'iPhone 15 Pro Max',
                'slug' => 'iphone-15-pro-max',
                'description' => 'Apple iPhone 15 Pro Max with A17 Pro chip, 256GB storage, ProRAW camera system. The ultimate iPhone experience.',
                'short_description' => 'Latest iPhone with A17 Pro chip and 256GB storage',
                'price' => 1199.99,
                'sale_price' => null,
                'sku' => 'IP15PM-256-TB',
                'stock_quantity' => 25,
                'category_id' => $smartphones->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Samsung Galaxy S24 Ultra',
                'slug' => 'samsung-galaxy-s24-ultra',
                'description' => 'Samsung Galaxy S24 Ultra with Snapdragon 8 Gen 3, 12GB RAM, 512GB storage, S Pen included.',
                'short_description' => 'Premium Android phone with S Pen and 512GB storage',
                'price' => 1299.99,
                'sale_price' => 1199.99,
                'sku' => 'SGS24U-512-12GB',
                'stock_quantity' => 18,
                'category_id' => $smartphones->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Dell XPS 13 Plus',
                'slug' => 'dell-xps-13-plus',
                'description' => 'Dell XPS 13 Plus with Intel Core i7-1360P, 16GB RAM, 512GB SSD. Ultra-portable and powerful.',
                'short_description' => 'Premium ultrabook with Intel Core i7 processor',
                'price' => 1499.99,
                'sale_price' => 1399.99,
                'sku' => 'XPS13-i7-16-512',
                'stock_quantity' => 8,
                'category_id' => $laptops->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'PlayStation 5',
                'slug' => 'playstation-5',
                'description' => 'Sony PlayStation 5 gaming console with ultra-high speed SSD, ray tracing, and 3D audio technology.',
                'short_description' => 'Next-gen gaming console with ray tracing',
                'price' => 499.99,
                'sale_price' => null,
                'sku' => 'PS5-STD-825GB',
                'stock_quantity' => 12,
                'category_id' => $gaming->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1606813907291-d86efa9b94db?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Xbox Series X',
                'slug' => 'xbox-series-x',
                'description' => 'Microsoft Xbox Series X with custom NVME SSD, 12 teraflops GPU, and Quick Resume technology.',
                'short_description' => 'Most powerful Xbox console ever made',
                'price' => 499.99,
                'sale_price' => 449.99,
                'sku' => 'XSX-1TB-12TF',
                'stock_quantity' => 8,
                'category_id' => $gaming->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1621259182978-fbf93132d53d?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Sony WH-1000XM5',
                'slug' => 'sony-wh-1000xm5',
                'description' => 'Premium noise-canceling headphones with industry-leading noise cancellation and 30-hour battery life.',
                'short_description' => 'Premium noise-canceling headphones',
                'price' => 399.99,
                'sale_price' => 349.99,
                'sku' => 'WH1000XM5-BLK',
                'stock_quantity' => 30,
                'category_id' => $audio->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'AirPods Pro (2nd generation)',
                'slug' => 'airpods-pro-2nd-gen',
                'description' => 'Apple AirPods Pro with H2 chip, personalized spatial audio, and up to 2x more active noise cancellation.',
                'short_description' => 'Latest AirPods Pro with H2 chip',
                'price' => 249.99,
                'sale_price' => null,
                'sku' => 'APP2-H2-ANC',
                'stock_quantity' => 45,
                'category_id' => $audio->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1588423771073-b8903fbb85b5?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Apple Magic Mouse',
                'slug' => 'apple-magic-mouse',
                'description' => 'Apple Magic Mouse with Multi-Touch surface, rechargeable battery, and seamless macOS integration.',
                'short_description' => 'Wireless mouse with Multi-Touch surface',
                'price' => 79.99,
                'sale_price' => null,
                'sku' => 'MM-MT-WHT',
                'stock_quantity' => 50,
                'category_id' => $accessories->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1527814050087-3793815479db?w=800']),
                'is_active' => true,
            ],
            [
                'name' => 'Logitech MX Master 3S',
                'slug' => 'logitech-mx-master-3s',
                'description' => 'Advanced wireless mouse with ultra-precise scrolling, app-specific customization, and multi-device connectivity.',
                'short_description' => 'Professional wireless mouse with precision tracking',
                'price' => 99.99,
                'sale_price' => 89.99,
                'sku' => 'MX3S-GRY-BT',
                'stock_quantity' => 35,
                'category_id' => $accessories->id,
                'images' => json_encode(['https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=800']),
                'is_active' => true,
            ],
        ];
        
        foreach ($products as $product) {
            Product::create($product);
        }
        
        $this->command->info('✅ Products seeded successfully');
    }
    
    private function seedOrders(): void
    {
        $this->command->info('🛒 Seeding orders...');
        
        $users = User::where('role', 'user')->get();
        $products = Product::all();
        
        $orderStatuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled'];
        
        for ($i = 0; $i < 30; $i++) {
            $user = $users->random();
            $status = $orderStatuses[array_rand($orderStatuses)];
            $itemsCount = rand(1, 4);
            $orderProducts = $products->random($itemsCount);
            
            $totalAmount = 0;
            $orderItems = [];
            
            foreach ($orderProducts as $product) {
                $quantity = rand(1, 3);
                $price = $product->sale_price ?? $product->price;
                $total = $quantity * $price;
                $totalAmount += $total;
                
                $orderItems[] = [
                    'product_id' => $product->id,
                    'quantity' => $quantity,
                    'price' => $price,
                    'total' => $total,
                ];
            }
            
            $order = Order::create([
                'user_id' => $user->id,
                'status' => $status,
                'total_amount' => $totalAmount,
                'shipping_address' => [
                    'name' => $user->name,
                    'address_line_1' => '123 Main St',
                    'city' => 'Sample City',
                    'state' => 'Sample State',
                    'postal_code' => '12345',
                    'country' => 'USA',
                    'phone' => $user->phone ?? '+1-555-0000',
                ],
                'payment_method' => 'cash_on_delivery',
                'payment_status' => $status === 'delivered' ? 'completed' : 'pending',
                'notes' => rand(0, 1) ? 'Please deliver to front door' : null,
                'created_at' => Carbon::now()->subDays(rand(1, 60)),
            ]);
            
            foreach ($orderItems as $item) {
                OrderItem::create(array_merge($item, ['order_id' => $order->id]));
            }
        }
        
        $this->command->info('✅ Orders seeded successfully');
    }
    
    private function seedReviews(): void
    {
        $this->command->info('⭐ Seeding reviews...');
        
        $users = User::where('role', 'user')->get();
        $products = Product::all();
        
        $reviewTexts = [
            'Excellent product! Highly recommended.',
            'Great quality and fast shipping.',
            'Good value for money.',
            'Very satisfied with this purchase.',
            'Product works as described.',
            'Outstanding quality and performance.',
            'Fast delivery and great customer service.',
            'Perfect for my needs.',
            'Would buy again.',
            'Exceeded my expectations.',
        ];
        
        $createdReviews = [];
        for ($i = 0; $i < 50; $i++) {
            $attempts = 0;
            do {
                $userId = $users->random()->id;
                $productId = $products->random()->id;
                $reviewKey = $userId . '-' . $productId;
                $attempts++;
            } while (in_array($reviewKey, $createdReviews) && $attempts < 10);
            
            if ($attempts < 10) {
                Review::create([
                    'user_id' => $userId,
                    'product_id' => $productId,
                    'rating' => rand(3, 5),
                    'title' => 'Product Review',
                    'comment' => $reviewTexts[array_rand($reviewTexts)],
                    'is_approved' => rand(0, 1),
                    'created_at' => Carbon::now()->subDays(rand(1, 30)),
                ]);
                $createdReviews[] = $reviewKey;
            }
        }
        
        $this->command->info('✅ Reviews seeded successfully');
    }
    
    private function seedCartItems(): void
    {
        $this->command->info('🛒 Seeding cart items...');
        
        $users = User::where('role', 'user')->take(3)->get();
        $products = Product::all();
        
        foreach ($users as $user) {
            $cartProducts = $products->random(rand(1, 3));
            
            foreach ($cartProducts as $product) {
                CartItem::create([
                    'user_id' => $user->id,
                    'product_id' => $product->id,
                    'quantity' => rand(1, 2),
                    'created_at' => Carbon::now()->subDays(rand(1, 7)),
                ]);
            }
        }
        
        $this->command->info('✅ Cart items seeded successfully');
    }
    
    private function seedWishlists(): void
    {
        $this->command->info('❤️ Seeding wishlists...');
        
        $users = User::where('role', 'user')->get();
        $products = Product::all();
        
        foreach ($users as $user) {
            $wishlistProducts = $products->random(rand(0, 4));
            
            foreach ($wishlistProducts as $product) {
                Wishlist::create([
                    'user_id' => $user->id,
                    'product_id' => $product->id,
                    'created_at' => Carbon::now()->subDays(rand(1, 15)),
                ]);
            }
        }
        
        $this->command->info('✅ Wishlists seeded successfully');
    }
}