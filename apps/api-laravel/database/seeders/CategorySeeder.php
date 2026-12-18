<?php

/**
 * Category Seeder - Cleaned seeder for real data only
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/CategorySeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class CategorySeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Categories will be added manually through admin panel with real data
        $this->command->info('Category seeder ready - add categories manually through admin panel');
    }
}