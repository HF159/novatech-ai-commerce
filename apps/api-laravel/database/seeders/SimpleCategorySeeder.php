<?php

/**
 * Simple Category Seeder - Creates flat categories that match React frontend expectations
 */

namespace Database\Seeders;

use App\Models\Category;
use App\Models\Product;
use Illuminate\Database\Seeder;
use Illuminate\Support\Str;

class SimpleCategorySeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Clear existing categories and products
        Product::truncate();
        Category::truncate();

        // Create simple flat categories that match frontend expectations
        // Only include the 5 active categories used in the frontend navigation
        $categories = [
            [
                'id' => 1,
                'name' => 'Laptops',
                'description' => 'Laptops and notebook computers for work, gaming, and personal use',
                'image' => 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=300'
            ],
            [
                'id' => 2,
                'name' => 'Smartphones',
                'description' => 'Latest smartphones, mobile phones, and accessories',
                'image' => 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=300'
            ],
            [
                'id' => 3,
                'name' => 'Gaming',
                'description' => 'Gaming consoles, accessories, and gaming gear',
                'image' => 'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=300'
            ],
            [
                'id' => 4,
                'name' => 'Audio',
                'description' => 'Headphones, speakers, and audio equipment',
                'image' => 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300'
            ],
            [
                'id' => 5,
                'name' => 'Accessories',
                'description' => 'Tech accessories, cables, cases, and more',
                'image' => 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=300'
            ]
        ];

        foreach ($categories as $categoryData) {
            Category::create([
                'id' => $categoryData['id'],
                'name' => $categoryData['name'],
                'slug' => Str::slug($categoryData['name']),
                'description' => $categoryData['description'],
                'image' => $categoryData['image'],
                'parent_id' => null, // Flat structure, no hierarchy
                'is_active' => true,
            ]);
        }

        $this->command->info('Simple categories created successfully!');
        
        // Create sample products for each category
        $this->createSampleProducts();
    }

    private function createSampleProducts(): void
    {
        $productsByCategory = [
            // Laptops (ID: 1)
            1 => [
                [
                    'name' => 'MacBook Air M2',
                    'description' => 'Ultra-thin laptop with M2 chip, 13-inch display, and all-day battery life',
                    'price' => 1199.00,
                    'sale_price' => 1099.00,
                    'stock_quantity' => 25,
                ],
                [
                    'name' => 'Dell XPS 13',
                    'description' => 'Premium ultrabook with Intel i7, 16GB RAM, and stunning InfinityEdge display',
                    'price' => 1399.00,
                    'stock_quantity' => 30,
                ],
                [
                    'name' => 'ASUS ROG Gaming Laptop',
                    'description' => 'High-performance gaming laptop with RTX 4070, 16GB RAM, and RGB keyboard',
                    'price' => 1599.00,
                    'sale_price' => 1449.00,
                    'stock_quantity' => 15
                ],
                [
                    'name' => 'Lenovo ThinkPad X1',
                    'description' => 'Business laptop with enterprise security, Intel i7, and professional design',
                    'price' => 1299.00,
                    'stock_quantity' => 20
                ],
                [
                    'name' => 'HP Spectre x360',
                    'description' => 'Convertible laptop with touchscreen, Intel Evo platform, and premium build',
                    'price' => 1199.00,
                    'stock_quantity' => 18
                ]
            ],
            
            // Smartphones (ID: 2)
            2 => [
                [
                    'name' => 'iPhone 15 Pro',
                    'description' => 'Latest iPhone with A17 Pro chip, titanium design, and advanced camera system',
                    'price' => 999.00,
                    'sale_price' => 949.00,
                    'stock_quantity' => 50,
                ],
                [
                    'name' => 'Samsung Galaxy S24 Ultra',
                    'description' => 'Premium Android smartphone with S Pen, 200MP camera, and AI features',
                    'price' => 1199.00,
                    'stock_quantity' => 35,
                ],
                [
                    'name' => 'Google Pixel 8 Pro',
                    'description' => 'AI-powered smartphone with exceptional photography and pure Android experience',
                    'price' => 899.00,
                    'sale_price' => 799.00,
                    'stock_quantity' => 40
                ],
                [
                    'name' => 'OnePlus 12',
                    'description' => 'Flagship killer with Snapdragon 8 Gen 3, fast charging, and premium design',
                    'price' => 799.00,
                    'stock_quantity' => 30
                ],
                [
                    'name' => 'iPhone 14',
                    'description' => 'Reliable iPhone with A15 Bionic chip, great cameras, and iOS ecosystem',
                    'price' => 699.00,
                    'sale_price' => 629.00,
                    'stock_quantity' => 45
                ]
            ],

            // Gaming (ID: 3)
            3 => [
                [
                    'name' => 'PlayStation 5',
                    'description' => 'Next-gen gaming console with ultra-fast SSD and haptic feedback',
                    'price' => 499.00,
                    'stock_quantity' => 20,
                ],
                [
                    'name' => 'Xbox Series X',
                    'description' => 'Most powerful Xbox ever with 4K gaming and quick resume features',
                    'price' => 499.00,
                    'stock_quantity' => 25,
                ],
                [
                    'name' => 'Steam Deck OLED',
                    'description' => 'Portable gaming PC with OLED display and access to Steam library',
                    'price' => 649.00,
                    'sale_price' => 599.00,
                    'stock_quantity' => 15
                ],
                [
                    'name' => 'Gaming Mechanical Keyboard',
                    'description' => 'RGB mechanical keyboard with Cherry MX switches and programmable keys',
                    'price' => 149.00,
                    'stock_quantity' => 40
                ],
                [
                    'name' => 'Gaming Mouse Pro',
                    'description' => 'High-precision gaming mouse with 25,000 DPI and customizable RGB',
                    'price' => 79.00,
                    'sale_price' => 69.00,
                    'stock_quantity' => 50
                ]
            ],

            // Audio (ID: 4)
            4 => [
                [
                    'name' => 'Sony WH-1000XM5',
                    'description' => 'Industry-leading noise canceling headphones with 30-hour battery',
                    'price' => 399.00,
                    'sale_price' => 349.00,
                    'stock_quantity' => 60,
                ],
                [
                    'name' => 'AirPods Pro 2nd Gen',
                    'description' => 'Premium wireless earbuds with adaptive transparency and spatial audio',
                    'price' => 249.00,
                    'stock_quantity' => 80,
                ],
                [
                    'name' => 'Bose QuietComfort 45',
                    'description' => 'Comfortable noise-canceling headphones with balanced sound signature',
                    'price' => 329.00,
                    'sale_price' => 279.00,
                    'stock_quantity' => 45
                ],
                [
                    'name' => 'JBL Charge 5',
                    'description' => 'Portable Bluetooth speaker with powerful bass and 20-hour playtime',
                    'price' => 179.00,
                    'stock_quantity' => 70
                ],
                [
                    'name' => 'Audio-Technica ATH-M50x',
                    'description' => 'Professional studio monitor headphones with exceptional clarity',
                    'price' => 149.00,
                    'stock_quantity' => 35
                ]
            ],

            // Accessories (ID: 5)
            5 => [
                [
                    'name' => 'Wireless Charging Pad',
                    'description' => '15W fast wireless charger compatible with iPhone and Android devices',
                    'price' => 39.00,
                    'sale_price' => 29.00,
                    'stock_quantity' => 100,
                ],
                [
                    'name' => 'USB-C Hub 7-in-1',
                    'description' => 'Versatile hub with HDMI, USB 3.0, SD card reader, and USB-C PD',
                    'price' => 59.00,
                    'stock_quantity' => 80
                ],
                [
                    'name' => 'Phone Stand Adjustable',
                    'description' => 'Aluminum phone stand with adjustable angle for desk and bedside use',
                    'price' => 24.99,
                    'stock_quantity' => 120
                ],
                [
                    'name' => 'Power Bank 20000mAh',
                    'description' => 'High-capacity power bank with fast charging and multiple USB ports',
                    'price' => 49.00,
                    'sale_price' => 39.00,
                    'stock_quantity' => 90
                ],
                [
                    'name' => 'Laptop Sleeve 13-inch',
                    'description' => 'Premium leather laptop sleeve with soft interior and magnetic closure',
                    'price' => 35.00,
                    'stock_quantity' => 60
                ]
            ]
        ];

        foreach ($productsByCategory as $categoryId => $products) {
            foreach ($products as $productData) {
                Product::create([
                    'name' => $productData['name'],
                    'slug' => Str::slug($productData['name']) . '-' . rand(1000, 9999),
                    'description' => $productData['description'],
                    'short_description' => substr($productData['description'], 0, 100) . '...',
                    'price' => $productData['price'],
                    'sale_price' => $productData['sale_price'] ?? null,
                    'sku' => 'SKU' . strtoupper(Str::random(6)),
                    'stock_quantity' => $productData['stock_quantity'],
                    'category_id' => $categoryId,
                    'images' => $this->getProductImages($categoryId, $productData['name']),
                    'is_active' => true,
                ]);
            }
        }

        // Add some additional random products to each active category (1-5 only)
        $activeCategories = Category::whereIn('id', [1, 2, 3, 4, 5])->get();
        foreach ($activeCategories as $category) {
            Product::factory(rand(15, 25))
                   ->forCategory($category->id)
                   ->active()
                   ->create();
        }

        $this->command->info('Sample products created successfully!');
    }

    /**
     * Get appropriate product images based on category and product name
     */
    private function getProductImages(int $categoryId, string $productName): array
    {
        // Define category-specific image collections from Unsplash
        $imageCollections = [
            1 => [ // Laptops
                'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1611186871348-b1ce696e52c9?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1484788984921-03950022c9ef?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&h=600&fit=crop'
            ],
            2 => [ // Smartphones
                'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1580910051074-3eb694886505?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=600&h=600&fit=crop'
            ],
            3 => [ // Gaming
                'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1552820728-8b83bb6b773f?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1486401899868-0e435ed85128?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=600&h=600&fit=crop'
            ],
            4 => [ // Audio
                'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1484704849700-f032a568e944?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1543512214-318c7553f230?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1558756520-22cfe5d382ca?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1487215078519-e21cc028cb29?w=600&h=600&fit=crop'
            ],
            5 => [ // Accessories
                'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1583394838336-acd977736f90?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1564466809058-bf4114613385?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1609081219090-a6d81d3085bf?w=600&h=600&fit=crop',
                'https://images.unsplash.com/photo-1601593346740-925612772716?w=600&h=600&fit=crop'
            ]
        ];

        // Get images for the category, fallback to general tech images
        $categoryImages = $imageCollections[$categoryId] ?? $imageCollections[1];
        
        // Return 3 random images from the category collection
        $shuffled = $categoryImages;
        shuffle($shuffled);
        return array_slice($shuffled, 0, 3);
    }
}