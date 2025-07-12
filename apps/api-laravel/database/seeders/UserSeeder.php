<?php

/**
 * User Seeder - Creates initial admin and test users
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/database/seeders/UserSeeder.php
 */

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
use App\Models\User;

class UserSeeder extends Seeder
{
    /**
     * Run the database seeds.
     */
    public function run(): void
    {
        // Create primary admin user
        User::create([
            'name' => 'Admin User',
            'email' => 'admin@admin.com',
            'password' => Hash::make('password'),
            'phone' => '+1234567890',
            'role' => User::ROLE_ADMIN,
            'email_verified_at' => now(),
        ]);

        // Create secondary admin user (original)
        User::create([
            'name' => 'Admin User',
            'email' => 'admin@ecommerce.local',
            'password' => Hash::make('password'),
            'phone' => '+1234567890',
            'role' => User::ROLE_ADMIN,
            'email_verified_at' => now(),
        ]);

        // Real users will be registered through the application

        $this->command->info('Users seeded successfully!');
    }
}