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
        $this->command->info('Starting simple database seeding...');
        
        // Use simple data seeder that matches database schema
        $this->call([
            SimpleDataSeeder::class,
        ]);
        
        $this->command->info('Database seeding completed successfully!');
    }
}