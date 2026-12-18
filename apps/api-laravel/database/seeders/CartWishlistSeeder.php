<?php

/**
 * Cart and Wishlist Seeder - Cleaned seeder for real data only
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/CartWishlistSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class CartWishlistSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Cart and wishlist items will be created when users interact with the application
        $this->command->info('Cart/Wishlist seeder ready - items will be created by user interactions');
    }
}