<?php

/**
 * Database Seeder - Seeds the database with initial data
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/DatabaseSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    /**
     * Seed the application's database.
     */
    public function run(): void
    {
        $this->command->info('Starting database seeding for real data only...');
        
        // Only seed essential admin users - all other data will be real
        $this->call([
            AdminUserSeeder::class,
        ]);
        
        $this->command->info('Database seeding completed - only admin users created.');
        $this->command->info('Add real categories, products, and users through the admin panel.');
    }
}