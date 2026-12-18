<?php

namespace Tests\Feature;

use App\Models\Category;
use App\Models\Product;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class CatalogTest extends TestCase
{
    use RefreshDatabase;

    public function test_product_list_is_public(): void
    {
        $category = Category::factory()->create(['is_active' => true]);
        Product::factory()->count(3)->create(['category_id' => $category->id, 'is_active' => true]);

        $this->getJson('/api/products')->assertOk();
    }

    public function test_product_detail_is_found_by_slug(): void
    {
        $product = Product::factory()->create(['is_active' => true]);

        $this->getJson("/api/products/{$product->slug}")
            ->assertOk()
            ->assertSee($product->name);
    }

    public function test_categories_are_listed(): void
    {
        $category = Category::factory()->create(['name' => 'Laptops', 'slug' => 'laptops', 'is_active' => true]);
        Product::factory()->create(['category_id' => $category->id, 'is_active' => true]); // empty categories are hidden

        $this->getJson('/api/categories')->assertOk()->assertSee('Laptops');
    }
}
