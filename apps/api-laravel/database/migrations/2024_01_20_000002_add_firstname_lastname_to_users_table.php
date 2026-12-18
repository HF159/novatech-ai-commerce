<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->string('firstName')->nullable()->after('name');
            $table->string('lastName')->nullable()->after('firstName');
        });
        
        // Migrate existing data: split existing 'name' field into firstName and lastName (PostgreSQL syntax)
        if (DB::getDriverName() !== 'pgsql') {
            return;
        }
        DB::statement("
            UPDATE users 
            SET \"firstName\" = CASE 
                    WHEN POSITION(' ' IN name) > 0 THEN SPLIT_PART(name, ' ', 1)
                    ELSE name
                END,
                \"lastName\" = CASE 
                    WHEN POSITION(' ' IN name) > 0 THEN SUBSTRING(name FROM POSITION(' ' IN name) + 1)
                    ELSE ''
                END
            WHERE \"firstName\" IS NULL
        ");
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->dropColumn(['firstName', 'lastName']);
        });
    }
};