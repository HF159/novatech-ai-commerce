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
        Schema::table('coupons', function (Blueprint $table) {
            $table->decimal('minimum_order_amount', 10, 2)->default(0)->after('discount_amount');
            $table->string('user_email')->nullable()->after('description');
            $table->string('created_by', 255)->nullable()->after('user_email');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::table('coupons', function (Blueprint $table) {
            $table->dropColumn(['minimum_order_amount', 'user_email', 'created_by']);
        });
    }
};