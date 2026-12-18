# 🚀 NovaTech E-Commerce Backend API

> Part of the [NovaTech monorepo](../../README.md). The fastest way to run everything is `make up` from the repo root.
> Comprehensive Laravel-based REST API powering the NovaTech e-commerce ecosystem

[![Laravel](https://img.shields.io/badge/Laravel-12.0-FF2D20?style=for-the-badge&logo=laravel)](https://laravel.com/)
[![PHP](https://img.shields.io/badge/PHP-8.2+-777BB4?style=for-the-badge&logo=php)](https://php.net/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql)](https://postgresql.org/)
[![Sanctum](https://img.shields.io/badge/Laravel_Sanctum-4.0-00D8FF?style=for-the-badge)](https://laravel.com/docs/sanctum)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

*🎓 University Graduation Project - Final Year Computer Science*

---

## ✨ Key Features

### 🔐 **Authentication & Security**
- 🛡️ **Laravel Sanctum** - Token-based API authentication
- 👥 **Role-Based Access** - Admin/User permission system
- 🔑 **Secure Password Reset** - Email-based token verification
- 🚫 **Admin Middleware** - Protected admin routes

### 🛒 **E-Commerce Core**
- 📦 **Product Management** - Full CRUD with categories and images
- 🛍️ **Shopping Cart** - Real-time cart operations
- ❤️ **Wishlist System** - Save and manage favorite products
- 📋 **Order Processing** - Complete order lifecycle management
- 🏷️ **Categories** - Hierarchical product organization
- ⭐ **Review System** - Product ratings and feedback

### 👨‍💼 **Admin Dashboard**
- 📊 **Analytics Dashboard** - Revenue, orders, customer metrics
- 📈 **Business Intelligence** - Sales trends and performance
- 🛠️ **Product Administration** - Inventory and catalog management
- 👥 **User Management** - Customer and admin account control
- 📋 **Order Administration** - Status updates and fulfillment

### 📧 **Email System**
- ✉️ **Order Confirmations** - Automated email notifications
- 🔐 **Password Reset** - Secure reset token delivery
- 📮 **Mailtrap Integration** - Development email testing
- ⚡ **Queue Processing** - Asynchronous email delivery

### 🗄️ **Database Architecture**
- ⚡ **PostgreSQL** - Production database
- 🧪 **SQLite** - Testing environment
- 🔄 **Comprehensive Migrations** - Database version control
- 🌱 **Rich Seeders** - Sample data generation
- 🏭 **Model Factories** - Test data generation

---

## 🏗️ API Architecture

### **📊 Complete API Overview - 31 Endpoints**

#### **🌐 Public API Routes (11 Endpoints)**
```
/api/
├── auth/
│   ├── POST /login           # User authentication
│   ├── POST /register        # User registration  
│   └── POST /forgot-password # Password reset
├── products/
│   ├── GET /products         # Product catalog with filters
│   ├── GET /search           # Advanced product search
│   ├── GET /featured         # Featured products
│   ├── GET /{slug}           # Product details
│   └── GET /{id}/related     # Related products
└── categories/
    ├── GET /categories       # Category listings
    ├── GET /tree             # Category hierarchy
    └── GET /{slug}/products  # Products by category
```

#### **🔐 Protected User Routes (13 Endpoints)**
```
/api/ (+ authentication)
├── auth/
│   ├── POST /logout          # Secure logout
│   ├── GET /user             # Current user profile
│   ├── PUT /profile          # Update profile
│   └── PUT /password         # Change password
├── cart/
│   ├── GET /cart             # Get cart items
│   ├── POST /cart            # Add to cart
│   ├── PUT /cart/{id}        # Update quantities
│   ├── DELETE /cart/{id}     # Remove items
│   ├── DELETE /cart          # Clear cart
│   └── POST /sync            # Sync cart data
├── wishlist/
│   ├── GET /wishlist         # Get wishlist
│   ├── POST /wishlist        # Add to wishlist
│   ├── DELETE /{id}          # Remove from wishlist
│   ├── DELETE /product/{id}  # Remove by product
│   └── POST /{id}/move-to-cart # Move to cart
└── orders/
    ├── GET /orders           # Order history
    ├── POST /orders          # Create order
    ├── GET /{orderNumber}    # Order details
    ├── POST /{orderNumber}/cancel # Cancel order
    ├── PATCH /{id}/status    # Update status
    └── GET /users/{id}/orders # Orders by user
```

#### **👨‍💼 Admin Routes (7 Endpoints)**
```
/api/admin/ (+ admin authentication)
├── dashboard/
│   ├── GET /stats            # Dashboard statistics
│   └── GET /analytics        # Analytics data
├── products/
│   ├── GET /products         # Admin product listing
│   └── GET /categories       # Category management
├── orders/
│   ├── GET /orders           # Admin order listing
│   └── PATCH /{id}/status    # Order status updates
└── users/
    ├── GET /users            # User management
    └── GET /customers        # Customer-only listing
```

---

## 🚀 Quick Start

### Prerequisites
- **PHP 8.2+** with required extensions
- **Composer** - PHP dependency manager
- **Node.js 18+** & **npm** - For frontend assets
- **PostgreSQL 16+** - Production database
- **Mail service** - For email functionality

### 1. Clone & Install
```bash
# Navigate to backend directory  
cd apps/api-laravel

# Install PHP dependencies
composer install

# Install JavaScript dependencies
npm install
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Generate application key
php artisan key:generate
```

**Configure Environment Variables:**
```env
# Application
APP_NAME=NovaTech
APP_ENV=local
APP_DEBUG=true
APP_URL=http://localhost:8000

# Database
DB_CONNECTION=pgsql
DB_HOST=127.0.0.1
DB_PORT=5432
DB_DATABASE=novatech_ecommerce
DB_USERNAME=your_username
DB_PASSWORD=your_password

# Email Configuration
MAIL_MAILER=smtp
MAIL_HOST=sandbox.smtp.mailtrap.io
MAIL_PORT=2525
MAIL_USERNAME=your_mailtrap_username
MAIL_PASSWORD=your_mailtrap_password

# Laravel Sanctum
SANCTUM_STATEFUL_DOMAINS=localhost:3000,localhost:5173
SESSION_DRIVER=database

# File Storage
FILESYSTEM_DISK=public
```

### 3. Database Setup
```bash
# Run database migrations with sample data
php artisan migrate:fresh --seed

# Create storage symlink
php artisan storage:link

# Clear configuration cache
php artisan config:clear
```

### 4. Start Development Services
```bash
# Start all development services (recommended)
composer run dev

# This starts:
# - Laravel development server (http://localhost:8000)
# - Queue worker for email processing  
# - Real-time logs with Laravel Pail
# - Vite development server for assets
```

### 5. Verify Installation
```bash
# Test API health
curl http://localhost:8000/api/health

# View API documentation
open http://localhost:8000/api/documentation

# Run tests
composer run test
```

---

## 🛠️ Tech Stack

### **Core Framework**
- 🚀 **Laravel 12** - Latest PHP framework with modern features
- 🐘 **PHP 8.2+** - Type declarations and performance improvements
- 🗄️ **PostgreSQL 16** - Robust relational database
- ⚡ **Vite** - Modern asset compilation

### **Authentication & Security**
- 🛡️ **Laravel Sanctum 4.0** - API token authentication
- 🔐 **JWT Integration** - Secure token management
- 👥 **Role-Based Permissions** - Admin/user access control
- 🛡️ **CSRF Protection** - Cross-site request forgery prevention

### **API & Documentation**
- 📚 **L5-Swagger** - Comprehensive API documentation
- 🌐 **RESTful APIs** - Standard HTTP methods and status codes
- 📝 **OpenAPI 3.0** - Industry-standard API specification
- 🔄 **CORS Support** - Cross-origin resource sharing

### **Email & Queues**
- 📧 **Laravel Mail** - Email sending and templating
- ⚡ **Queue System** - Asynchronous job processing
- 📮 **Mailtrap** - Email testing in development
- 🎨 **Blade Templates** - Professional HTML emails

### **Testing & Quality**
- 🧪 **PHPUnit** - Comprehensive test suite
- 🏭 **Model Factories** - Test data generation
- 🌱 **Database Seeders** - Sample data creation
- 🎯 **Laravel Pint** - Code formatting and standards

---

## 📁 Project Structure

```
app/
├── Http/
│   ├── Controllers/
│   │   ├── Api/              # API endpoints
│   │   │   ├── Admin/        # Admin-specific endpoints
│   │   │   ├── AuthController.php
│   │   │   ├── CartController.php
│   │   │   ├── ProductController.php
│   │   │   └── OrderController.php
│   │   └── Admin/            # Web admin controllers
│   ├── Middleware/
│   │   ├── AdminMiddleware.php
│   │   └── SanctumAuth.php
│   └── Requests/             # Form validation
├── Models/                   # Eloquent models
│   ├── User.php
│   ├── Product.php
│   ├── Order.php
│   ├── CartItem.php
│   └── Category.php
├── Mail/                     # Email classes
│   ├── OrderConfirmation.php
│   └── PasswordResetOTP.php
└── Services/                 # Business logic
    └── CouponService.php

database/
├── migrations/               # Database schema
├── seeders/                  # Sample data
├── factories/                # Test data generators
└── factories/

config/
├── sanctum.php              # API authentication
├── l5-swagger.php           # API documentation
├── mail.php                 # Email configuration
└── cors.php                 # CORS settings
```

---

## 🔑 Key Features

### 🛡️ **Authentication System**
```php
// Sanctum token-based authentication
Route::middleware('auth:sanctum')->group(function () {
    Route::get('/user', [AuthController::class, 'user']);
    Route::post('/logout', [AuthController::class, 'logout']);
});

// Admin-only routes
Route::middleware(['auth:sanctum', 'admin'])->group(function () {
    Route::get('/admin/dashboard/stats', [AdminController::class, 'stats']);
});
```

### 📦 **Product Management**
- **Rich Product Data**: Name, description, price, SKU, stock, images
- **Category Hierarchy**: Nested categories with slugs
- **Image Handling**: Multiple images per product with validation
- **Inventory Tracking**: Stock levels and availability status
- **SEO-Friendly URLs**: Slug-based product routing

### 🛒 **Shopping Cart System**
```php
// Add to cart with validation
public function addToCart(Request $request) {
    $cartItem = CartItem::updateOrCreate([
        'user_id' => auth()->id(),
        'product_id' => $request->product_id,
    ], [
        'quantity' => $request->quantity,
        'price' => $product->price,
    ]);
    
    return response()->json($cartItem);
}
```

### 📊 **Admin Dashboard Analytics**
```php
// Real-time dashboard statistics
public function dashboardStats() {
    return [
        'total_revenue' => Order::sum('total_amount'),
        'total_orders' => Order::count(),
        'total_customers' => User::where('role', 'user')->count(),
        'total_products' => Product::count(),
        'recent_orders' => Order::with('user')->latest()->take(5)->get(),
        'top_products' => Product::withCount('orderItems')->get(),
    ];
}
```

---

## 🌐 API Documentation

### **Interactive Documentation**
- **Swagger UI**: `http://localhost:8000/api/documentation`
- **ReDoc**: Alternative documentation view
- **Postman Collection**: Importable API collection
- **OpenAPI 3.0**: Industry-standard specification

### **Sample API Calls**
```bash
# Authentication
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@novatech.com", "password": "password"}'

# Get products with filters
curl -X GET "http://localhost:8000/api/products?category=electronics&min_price=100&max_price=1000" \
  -H "Accept: application/json"

# Add to cart (authenticated)
curl -X POST http://localhost:8000/api/cart \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'

# Admin dashboard stats
curl -X GET http://localhost:8000/api/admin/dashboard/stats \
  -H "Authorization: Bearer {admin_token}" \
  -H "Accept: application/json"
```

---

## 🧪 Testing & Development

### **Development Commands**
```bash
# Start all development services
composer run dev

# Individual services
php artisan serve              # Laravel server
php artisan queue:listen       # Email queue worker
php artisan pail              # Real-time logs
npm run dev                   # Vite asset compilation

# Database operations
php artisan migrate:fresh --seed  # Fresh DB with data
php artisan db:seed              # Add sample data only
php artisan migrate              # Run pending migrations

# Testing & Quality
composer run test             # Run test suite
./vendor/bin/pint            # Format code
php artisan test --coverage  # Test with coverage
```

### **Database Seeding**
```bash
# Complete sample data
php artisan db:seed

# Specific seeders
php artisan db:seed --class=AdminUserSeeder
php artisan db:seed --class=ProductSeeder
php artisan db:seed --class=CategorySeeder
```

**Sample Admin Credentials:**
- **Email**: `admin@novatech.com`
- **Password**: `password`

**Sample User Credentials:**
- **Email**: `user@novatech.com`
- **Password**: `password`

---

## 🔧 Configuration

### **Laravel Sanctum Setup**
```php
// config/sanctum.php
'stateful' => explode(',', env('SANCTUM_STATEFUL_DOMAINS', 'localhost,localhost:3000,127.0.0.1,127.0.0.1:8000,::1')),

'expiration' => null, // Tokens don't expire

'middleware' => [
    'verify_csrf_token' => App\Http\Middleware\VerifyCsrfToken::class,
    'encrypt_cookies' => App\Http\Middleware\EncryptCookies::class,
],
```

### **CORS Configuration**
```php
// config/cors.php - Frontend integration
'paths' => ['api/*'],
'allowed_methods' => ['*'],
'allowed_origins' => ['http://localhost:3000', 'http://localhost:5173'],
'allowed_headers' => ['*'],
'supports_credentials' => true,
```

### **Email Configuration**
```env
# Mailtrap for development
MAIL_MAILER=smtp
MAIL_HOST=sandbox.smtp.mailtrap.io
MAIL_PORT=2525
MAIL_USERNAME=your_username
MAIL_PASSWORD=your_password
MAIL_ENCRYPTION=tls

# Production email service
# MAIL_MAILER=ses
# AWS_ACCESS_KEY_ID=your_key
# AWS_SECRET_ACCESS_KEY=your_secret
```

---

## 📚 Integration & Ecosystem

This Laravel backend powers the entire **NovaTech E-Commerce Ecosystem**:

### **🌐 React Frontend** (`../final-project/`)
- **Authentication**: JWT token management
- **Product Catalog**: Search, filters, categories
- **Shopping Cart**: Real-time cart operations
- **User Dashboard**: Orders, profile, wishlist
- **Admin Panel**: Management interface

### **🤖 FastAPI AI Service** (`../fastapi-ecomm/`)
- **Product Data**: API endpoints for AI recommendations
- **User Context**: Shopping behavior analysis
- **Order Integration**: Purchase pattern insights

### **📱 Flutter Mobile App** (`../myapp/`)
- **Business Intelligence**: Analytics and reports
- **Admin Access**: Mobile management interface  
- **Real-time Data**: Shared database access

---

## 🚀 Production Deployment

### **Environment Configuration**
```bash
# Production environment
APP_ENV=production
APP_DEBUG=false
APP_URL=https://your-domain.com

# Secure session configuration
SESSION_SECURE_COOKIE=true
SESSION_HTTP_ONLY=true
SESSION_SAME_SITE=strict

# Production database
DB_CONNECTION=pgsql
DB_HOST=your-production-host
DB_DATABASE=novatech_production

# Production email service
MAIL_MAILER=ses
AWS_ACCESS_KEY_ID=your_production_key
AWS_SECRET_ACCESS_KEY=your_production_secret
```

### **Production Checklist**
- [ ] Environment variables secured
- [ ] Database migrations run
- [ ] SSL certificates configured
- [ ] Queue workers running
- [ ] Storage permissions set
- [ ] Logs monitoring configured
- [ ] Backup strategy implemented

---

## 🤝 Contributing

This is a university graduation project showcasing modern Laravel development practices.

### **Development Standards**
- **PSR-12** code formatting with Laravel Pint
- **PHPUnit** testing for all features
- **Type declarations** for all methods
- **Eloquent relationships** properly defined
- **API resources** for consistent responses
- **Form requests** for validation

### **Code Quality**
```bash
# Format code
./vendor/bin/pint

# Run tests
php artisan test

# Generate API docs
php artisan l5-swagger:generate
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../../LICENSE) file for details.

---

## 👨‍🎓 Academic Achievement

**NovaTech E-Commerce Backend API**  
*Final Year Computer Science Project*  
*University Graduation Project - 2024*

**Technical Implementation:**
- ✅ **31 RESTful API endpoints** with complete CRUD operations
- ✅ **Laravel Sanctum authentication** with role-based access
- ✅ **Comprehensive testing suite** with model factories
- ✅ **Professional email system** with queue processing  
- ✅ **Admin dashboard** with real-time analytics
- ✅ **Production-ready architecture** with security best practices

**🎯 Demonstrates mastery of modern PHP/Laravel development, API design, and enterprise-grade backend architecture.**

---

**🚀 Powering the next generation of AI-enhanced e-commerce!**