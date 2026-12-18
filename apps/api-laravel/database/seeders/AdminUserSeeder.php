<?php

namespace Database\Seeders;

use Illuminate\Database\Console\Seeds\WithoutModelEvents;
use Illuminate\Database\Seeder;
use App\Models\User;
use Illuminate\Support\Facades\Hash;

class AdminUserSeeder extends Seeder
{
    /**
     * Run the database seeds for admin users.
     */
    public function run(): void
    {
        // Primary admin user (as expected by React frontend)
        User::firstOrCreate([
            'email' => 'admin@admin.com'
        ], [
            'name' => 'Admin User',
            'firstName' => 'Admin',
            'lastName' => 'User',
            'email' => 'admin@admin.com',
            'password' => Hash::make('password'),
            'role' => User::ROLE_ADMIN,
            'phone' => '+1234567890',
            'email_verified_at' => now(),
        ]);

        // Secondary admin user (as expected by React frontend)
        User::firstOrCreate([
            'email' => 'admin@ecommerce.local'
        ], [
            'name' => 'Secondary Admin',
            'firstName' => 'Secondary',
            'lastName' => 'Admin',
            'email' => 'admin@ecommerce.local',
            'password' => Hash::make('password'),
            'role' => User::ROLE_ADMIN,
            'phone' => '+1234567891',
            'email_verified_at' => now(),
        ]);

        $this->command->info('Admin users created successfully!');
        $this->command->info('- admin@admin.com / password');
        $this->command->info('- admin@ecommerce.local / password');
    }
}
