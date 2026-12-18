<?php

/**
 * API Routes - Defines all API endpoints for the e-commerce platform
 * File: /mnt/c/Users/malia/OneDrive/Desktop/fyp/backend/routes/api.php
 */

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

// Import all controllers
use App\Http\Controllers\Api\AuthController;
use App\Http\Controllers\Api\ProductController;
use App\Http\Controllers\Api\CategoryController;
use App\Http\Controllers\Api\CartController;
use App\Http\Controllers\Api\OrderController;
use App\Http\Controllers\Api\WishlistController;
use App\Http\Controllers\Admin\ProductController as AdminProductController;
use App\Http\Controllers\Admin\CategoryController as AdminCategoryController;
use App\Http\Controllers\Admin\OrderController as AdminOrderController;
use App\Http\Controllers\Admin\UserController as AdminUserController;
use App\Http\Controllers\Api\Admin\AdminDashboardController;
use App\Http\Controllers\Api\Admin\AdminEmailController;
use App\Http\Controllers\Api\Admin\AdminCouponController;
use App\Http\Controllers\Api\Admin\AdminMarketingController;
use App\Http\Controllers\Api\CouponController;

/*
|--------------------------------------------------------------------------
| API Routes
|--------------------------------------------------------------------------
|
| Here is where you can register API routes for your application. These
| routes are loaded by the RouteServiceProvider and all of them will
| be assigned to the "api" middleware group. Make something great!
|
*/

// Public Authentication Routes
Route::prefix('auth')->group(function () {
    Route::post('/register', [AuthController::class, 'register']);
    Route::post('/login', [AuthController::class, 'login'])->name('login');
    Route::post('/forgot-password', [AuthController::class, 'forgotPassword']);
    Route::post('/reset-password', [AuthController::class, 'resetPassword']);
    
    // OTP-based email verification and password reset
    Route::post('/send-email-verification-otp', [AuthController::class, 'sendEmailVerificationOTP']);
    Route::post('/verify-email-otp', [AuthController::class, 'verifyEmailOTP']);
    Route::post('/send-password-reset-otp', [AuthController::class, 'sendPasswordResetOTP']);
    Route::post('/verify-password-reset-otp', [AuthController::class, 'verifyPasswordResetOTP']);
    Route::post('/reset-password-with-otp', [AuthController::class, 'resetPasswordWithOTP']);
});

// Product Routes (Public)
Route::prefix('products')->group(function () {
    Route::get('/', [ProductController::class, 'index']);
    Route::get('/search', [ProductController::class, 'search']);
    Route::get('/{slug}', [ProductController::class, 'show']);
    Route::get('/{productId}/related', [ProductController::class, 'related']);
});

// Category Routes (Public)
Route::prefix('categories')->group(function () {
    Route::get('/', [CategoryController::class, 'index']);
});

// Coupon Routes (Public)
Route::prefix('coupons')->group(function () {
    Route::post('/validate', [CouponController::class, 'validateCoupon']);
    Route::get('/active', [CouponController::class, 'getActiveCoupons']);
});

// Protected User Routes (Require Authentication)
Route::middleware('sanctum.auth')->group(function () {
    
    // User Authentication Routes
    Route::post('/auth/logout', [AuthController::class, 'logout']);
    Route::get('/auth/user', [AuthController::class, 'user']);
    Route::put('/auth/profile', [AuthController::class, 'updateProfile']);
    Route::put('/auth/password', [AuthController::class, 'changePassword']);
    
    // Shopping Cart Routes
    Route::prefix('cart')->group(function () {
        Route::get('/', [CartController::class, 'index']);
        Route::post('/', [CartController::class, 'store']);
        Route::put('/{id}', [CartController::class, 'update']);
        Route::delete('/{id}', [CartController::class, 'destroy']);
        Route::delete('/', [CartController::class, 'clear']);
        Route::post('/sync', [CartController::class, 'sync']);
    });
    
    // Order Routes
    Route::prefix('orders')->group(function () {
        Route::get('/', [OrderController::class, 'index']);
        Route::post('/', function(Request $request) {
            \Log::info('Order route hit', ['user' => $request->user() ? $request->user()->id : 'anonymous']);
            return app(OrderController::class)->store($request);
        });
        Route::get('/{orderNumber}', [OrderController::class, 'show']);
        Route::post('/{orderNumber}/cancel', [OrderController::class, 'cancel']);
        Route::patch('/{id}/status', [OrderController::class, 'updateStatus']);
    });
    
    // User-specific order routes (Expected by React order service)
    Route::get('/users/{user_id}/orders', [OrderController::class, 'getOrdersByUserId']);
    
    // User Routes (Protected)
    Route::prefix('users')->group(function () {
        // Admin-only user management (the list exposes emails, phones and spend)
        Route::middleware('admin')->group(function () {
            Route::get('/', [AdminUserController::class, 'index']);
            Route::put('/{id}', [AdminUserController::class, 'update']);
            Route::delete('/{id}', [AdminUserController::class, 'destroy']);
        });
    });
    
    // Wishlist Routes
    Route::prefix('wishlist')->group(function () {
        Route::get('/', [WishlistController::class, 'index']);
        Route::post('/', [WishlistController::class, 'store']);
        Route::delete('/{id}', [WishlistController::class, 'destroy']);
        Route::delete('/product/{productId}', [WishlistController::class, 'removeByProduct']);
        Route::delete('/', [WishlistController::class, 'clear']);
        Route::post('/{id}/move-to-cart', [WishlistController::class, 'moveToCart']);
    });
    
    // Coupon Routes (Protected)
    Route::prefix('coupons')->group(function () {
        Route::post('/apply', [CouponController::class, 'applyCoupon']);
        Route::delete('/remove', [CouponController::class, 'removeCoupon']);
        Route::get('/applied', [CouponController::class, 'getAppliedCoupon']);
    });
    
    // Product Management (Admin only)
    Route::middleware('admin')->prefix('products')->group(function () {
        Route::post('/', [AdminProductController::class, 'store']);
        Route::put('/{id}', [AdminProductController::class, 'update']);
        Route::delete('/{id}', [AdminProductController::class, 'destroy']);
    });
    
    // Category Management (Admin only)
    Route::middleware('admin')->prefix('categories')->group(function () {
        Route::post('/', [AdminCategoryController::class, 'store']);
        Route::put('/{id}', [AdminCategoryController::class, 'update']);
        Route::delete('/{id}', [AdminCategoryController::class, 'destroy']);
    });
});

// Public Admin Email and Coupon Routes (No Authentication Required)
Route::prefix('admin')->group(function () {
    // Email Management (No Auth)
    Route::post('/send-email', [AdminEmailController::class, 'sendCustomEmail']);
    Route::post('/send-email-to-user', [AdminEmailController::class, 'sendEmailToUser']);
    Route::post('/send-custom-email', [AdminEmailController::class, 'sendFullyCustomEmail']);
    Route::post('/emails', [AdminMarketingController::class, 'sendMarketingEmail']);
    
    // Coupon Management (No Auth)
    Route::post('/coupons/create', [AdminCouponController::class, 'createCustomCoupon']);
    Route::post('/coupons/quick-create', [AdminCouponController::class, 'quickCreateCoupon']);
    Route::post('/coupons', [AdminMarketingController::class, 'createCoupon']);
});

// Admin Routes (Require Admin Role)
Route::middleware(['sanctum.auth', 'admin'])->prefix('admin')->group(function () {
    
    // Admin Dashboard Routes (Expected by React Admin Service)
    Route::get('/dashboard/stats', [AdminDashboardController::class, 'stats']);
    
    // Admin Customer Management (Expected by React Admin Service)
    Route::get('/customers', [AdminUserController::class, 'customers']);
    
    // Admin User Management (Expected by React Admin Service)
    Route::get('/users', [AdminUserController::class, 'index']);
    Route::post('/users', [AdminUserController::class, 'store']);
    Route::put('/users/{id}', [AdminUserController::class, 'update']);
    Route::delete('/users/{id}', [AdminUserController::class, 'destroy']);
    
    // Admin Order Management (Expected by React Admin Service)
    Route::get('/orders', [AdminOrderController::class, 'index']);
    Route::get('/orders/{id}', [AdminOrderController::class, 'show']);
    Route::patch('/orders/{id}/status', [AdminOrderController::class, 'updateStatus']);
    
    // Admin Category Management (Expected by React Admin Service)
    Route::get('/categories', [AdminCategoryController::class, 'index']);
    Route::post('/categories', [AdminCategoryController::class, 'store']);
    Route::put('/categories/{id}', [AdminCategoryController::class, 'update']);
    Route::delete('/categories/{id}', [AdminCategoryController::class, 'destroy']);
    
    // Admin Product Management (Expected by React Admin Service)
    Route::get('/products', [AdminProductController::class, 'index']);
    Route::post('/products', [AdminProductController::class, 'store']);
    Route::put('/products/{id}', [AdminProductController::class, 'update']);
    Route::delete('/products/{id}', [AdminProductController::class, 'destroy']);
    
    // Admin Email Management (Protected)
    Route::get('/users/for-email', [AdminEmailController::class, 'getUsersForEmail']);
    
    // Admin Coupon Management (Protected)
    Route::get('/coupons', [AdminCouponController::class, 'index']);
    Route::delete('/coupons/{id}', [AdminCouponController::class, 'destroy']);
    
    // Admin Marketing Management (Protected)
    Route::get('/users/with-cart', [AdminMarketingController::class, 'getUsersWithCart']);
    Route::get('/users/with-wishlist', [AdminMarketingController::class, 'getUsersWithWishlist']);
    Route::get('/users/{user_id}/cart', [AdminMarketingController::class, 'getUserCart']);
    Route::get('/users/{user_id}/wishlist', [AdminMarketingController::class, 'getUserWishlist']);
});

// Fallback route for undefined API endpoints
Route::fallback(function () {
    return response()->json([
        'message' => 'API endpoint not found'
    ], 404);
});