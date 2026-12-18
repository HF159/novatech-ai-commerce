<?php

/**
 * Product Seeder - Cleaned seeder for real data only
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/ProductSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class ProductSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Products will be added manually through admin panel with real data
        $this->command->info('Product seeder ready - add products manually through admin panel');
    }
}