<?php

/**
 * Order Seeder - Cleaned seeder for real data only
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/OrderSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class OrderSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Orders will be created when customers place real orders
        $this->command->info('Order seeder ready - orders will be created by customer purchases');
    }
}