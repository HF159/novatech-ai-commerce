<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class SimpleDataSeeder extends Seeder
{
    public function run(): void
    {
        // Call only essential seeders for real data
        $this->call([
            AdminUserSeeder::class,
        ]);
        
        $this->command->info('Simple data seeding completed - only admin users created');
    }
}