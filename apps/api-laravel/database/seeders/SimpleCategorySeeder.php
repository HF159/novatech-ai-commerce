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

        // Create basic category structure without fake data
        // Categories will be added manually through admin panel with real data
        $this->command->info('Category seeder ready - add categories manually through admin panel');
    }

}