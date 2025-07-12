<?php

/**
 * Review Seeder - Cleaned seeder for real data only
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/ReviewSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class ReviewSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Reviews will be created when customers write real product reviews
        $this->command->info('Review seeder ready - reviews will be created by real customers');
    }
}