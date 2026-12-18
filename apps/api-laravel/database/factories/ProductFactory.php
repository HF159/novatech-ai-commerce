<?php

/**
 * Product Factory - Creates fake product data for testing
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/factories/ProductFactory.php
 */

namespace Database\Factories;

use App\Models\Product;
use App\Models\Category;
use Illuminate\Database\Eloquent\Factories\Factory;
use Illuminate\Support\Str;

/**
 * @extends \Illuminate\Database\Eloquent\Factories\Factory<\App\Models\Product>
 */
class ProductFactory extends Factory
{
    protected $model = Product::class;

    /**
     * Define the model's default state.
     *
     * @return array<string, mixed>
     */
    public function definition(): array
    {
        $name = fake()->words(rand(2, 4), true);
        $price = fake()->randomFloat(2, 10, 500);
        $salePrice = fake()->boolean(30) ? fake()->randomFloat(2, $price * 0.5, $price * 0.9) : null;
        
        return [
            'name' => ucwords($name),
            'slug' => Str::slug($name) . '-' . fake()->unique()->randomNumber(4),
            'description' => fake()->paragraphs(rand(2, 4), true),
            'short_description' => fake()->optional(0.8)->sentence(rand(10, 20)),
            'price' => $price,
            'sale_price' => $salePrice,
            'sku' => fake()->boolean(80) ? fake()->unique()->regexify('[A-Z]{2}[0-9]{6}') : null,
            'stock_quantity' => fake()->numberBetween(0, 100),
            'category_id' => Category::factory(),
            'images' => fake()->optional(0.8)->randomElements($this->getRandomProductImages(), rand(1, 3)),
            'is_active' => fake()->boolean(85), // 85% chance of being active
        ];
    }

    /**
     * Indicate that the product is active.
     */
    public function active(): static
    {
        return $this->state(fn (array $attributes) => [
            'is_active' => true,
        ]);
    }

    /**
     * Indicate that the product is inactive.
     */
    public function inactive(): static
    {
        return $this->state(fn (array $attributes) => [
            'is_active' => false,
        ]);
    }


    /**
     * Indicate that the product is on sale.
     */
    public function onSale(): static
    {
        return $this->state(function (array $attributes) {
            $price = $attributes['price'] ?? fake()->randomFloat(2, 10, 500);
            return [
                'sale_price' => fake()->randomFloat(2, $price * 0.5, $price * 0.9),
            ];
        });
    }

    /**
     * Indicate that the product is out of stock.
     */
    public function outOfStock(): static
    {
        return $this->state(fn (array $attributes) => [
            'stock_quantity' => 0,
        ]);
    }

    /**
     * Indicate that the product has low stock.
     */
    public function lowStock(): static
    {
        return $this->state(fn (array $attributes) => [
            'stock_quantity' => fake()->numberBetween(1, 5),
        ]);
    }

    /**
     * Set the product category.
     */
    public function forCategory($categoryId): static
    {
        return $this->state(fn (array $attributes) => [
            'category_id' => $categoryId,
        ]);
    }

    /**
     * Get random product images from Unsplash
     */
    private function getRandomProductImages(): array
    {
        return [
            // General tech/electronics images
            'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1493711662062-fa541adb3fc8?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1484788984921-03950022c9ef?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1552820728-8b83bb6b773f?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1484704849700-f032a568e944?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1583394838336-acd977736f90?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1564466809058-bf4114613385?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1580910051074-3eb694886505?w=600&h=600&fit=crop',
            'https://images.unsplash.com/photo-1558756520-22cfe5d382ca?w=600&h=600&fit=crop'
        ];
    }
}