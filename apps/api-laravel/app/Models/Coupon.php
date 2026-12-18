<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\SoftDeletes;

class Coupon extends Model
{
    use HasFactory, SoftDeletes;

    protected $fillable = [
        'code',
        'discount_type',
        'discount_amount',
        'usage_limit',
        'used_count',
        'expires_at',
        'is_active',
        'description',
        'minimum_order_amount',
        'user_email',
        'created_by'
    ];

    protected $casts = [
        'expires_at' => 'datetime',
        'is_active' => 'boolean',
        'discount_amount' => 'decimal:2',
        'usage_limit' => 'integer',
        'used_count' => 'integer',
        'minimum_order_amount' => 'decimal:2'
    ];

    public function isValid()
    {
        return $this->is_active && 
               (!$this->expires_at || $this->expires_at > now()) &&
               (!$this->usage_limit || $this->used_count < $this->usage_limit);
    }

    public function isExpired()
    {
        return $this->expires_at && $this->expires_at < now();
    }

    public function incrementUsage()
    {
        $this->increment('used_count');
    }

    public function orders()
    {
        return $this->hasMany(Order::class);
    }
}