<?php

/**
 * Migration to clean up unused categories and migrate their products
 * This migration handles the removal of Tablets, Smart Watches, and Cameras categories
 * and moves any existing products to the Accessories category
 */

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;
use Illuminate\Support\Facades\DB;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        // First, migrate any existing products from unused categories to Accessories (ID: 5)
        $unusedCategoryIds = [6, 7, 8]; // Tablets, Smart Watches, Cameras
        $accessoriesCategoryId = 5;

        // Check if there are products in the unused categories and migrate them
        $productsToMigrate = DB::table('products')
            ->whereIn('category_id', $unusedCategoryIds)
            ->count();

        if ($productsToMigrate > 0) {
            DB::table('products')
                ->whereIn('category_id', $unusedCategoryIds)
                ->update(['category_id' => $accessoriesCategoryId]);
            
            echo "Migrated {$productsToMigrate} products from unused categories to Accessories.\n";
        }

        // Remove the unused categories
        DB::table('categories')->whereIn('id', $unusedCategoryIds)->delete();
        
        echo "Deleted unused categories: Tablets (6), Smart Watches (7), Cameras (8).\n";
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        // Recreate the deleted categories
        DB::table('categories')->insert([
            [
                'id' => 6,
                'name' => 'Tablets',
                'slug' => 'tablets',
                'description' => 'Tablets and e-readers for entertainment and productivity',
                'image' => 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=300',
                'parent_id' => null,
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now(),
            ],
            [
                'id' => 7,
                'name' => 'Smart Watches',
                'slug' => 'smart-watches',
                'description' => 'Smartwatches and fitness trackers',
                'image' => 'https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=300',
                'parent_id' => null,
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now(),
            ],
            [
                'id' => 8,
                'name' => 'Cameras',
                'slug' => 'cameras',
                'description' => 'Digital cameras, action cameras, and photography equipment',
                'image' => 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=300',
                'parent_id' => null,
                'is_active' => true,
                'created_at' => now(),
                'updated_at' => now(),
            ]
        ]);

        echo "Restored unused categories: Tablets (6), Smart Watches (7), Cameras (8).\n";
        echo "Note: Products that were migrated to Accessories will remain there.\n";
    }
};