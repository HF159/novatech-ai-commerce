# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

```bash
# Install PHP dependencies
composer install

# Install JavaScript dependencies
npm install

# Start development server with all services (Laravel, Queue, Logs, Vite)
composer run dev

# Alternative: Start individual services
php artisan serve              # Laravel development server
php artisan queue:listen       # Queue worker
php artisan pail              # Real-time logs
npm run dev                   # Vite development server

# Database setup and management
php artisan migrate:fresh --seed  # Fresh database with sample data
php artisan migrate               # Run migrations
php artisan db:seed              # Seed database

# Code quality and testing
composer run test             # Run PHPUnit tests
php artisan test             # Alternative test command
./vendor/bin/pint            # Laravel Pint code formatter

# API documentation
php artisan l5-swagger:generate  # Generate Swagger documentation
# View at: http://localhost/api/documentation

# Storage and cache
php artisan storage:link     # Create storage symlink
php artisan config:clear     # Clear configuration cache
php artisan cache:clear      # Clear application cache
```

## Architecture Overview

This is a Laravel 12 e-commerce backend API serving as a university final year project. The system provides a complete REST API for an e-commerce platform with advanced features.

### Core Technologies
- **Laravel 12** with PHP 8.2+ for backend API
- **Laravel Sanctum** for API authentication and token management
- **PostgreSQL** as primary database (SQLite for testing)
- **L5-Swagger** for comprehensive API documentation
- **Vite** for frontend asset compilation
- **Tailwind CSS** for styling
- **Mailtrap** for email testing and development

### Database Architecture
The system uses a normalized database structure with the following key entities:
- `users` - User accounts with role-based access (user/admin)
- `products` - Product catalog with categories, inventory, and images
- `categories` - Hierarchical product categorization
- `orders` / `order_items` - Order management with detailed tracking
- `cart_items` - Shopping cart functionality
- `wishlists` - User wishlist management
- `reviews` - Product reviews and ratings

### Authentication & Authorization
- **Laravel Sanctum** token-based authentication
- **Role-based access control** with admin/user roles
- **AdminMiddleware** for admin-only routes protection
- **SanctumAuth** middleware for API authentication
- Password reset functionality with secure email tokens

### API Structure
The API follows RESTful conventions with clear separation:

#### Public API Routes (`/api/`) - 11 Endpoints
- **Authentication (3 endpoints)**: 
  - `POST /auth/login` - User authentication with Sanctum tokens
  - `POST /auth/register` - User registration with validation
  - `POST /auth/forgot-password` - Password reset request
- **Products (5 endpoints)**: 
  - `GET /products` - Catalog browsing with filters, pagination, and sorting
  - `GET /products/search` - Advanced product search
  - `GET /products/featured` - Featured products showcase
  - `GET /products/{slug}` - Product details with related products
  - `GET /products/{productId}/related` - Related products (React-specific endpoint)
- **Categories (3 endpoints)**: 
  - `GET /categories` - Category listings with hierarchies
  - `GET /categories/tree` - Category tree structure for navigation
  - `GET /categories/{slug}/products` - Products by category

#### Protected User Routes (`/api/` + auth) - 13 Endpoints
- **Authentication Management (4 endpoints)**: 
  - `POST /auth/logout` - Secure logout with token revocation
  - `GET /auth/user` - Get current user profile
  - `PUT /auth/profile` - Update user information and preferences
  - `PUT /auth/password` - Change user password
- **Cart Management (6 endpoints)**: 
  - `GET /cart` - Get user's cart items with totals
  - `POST /cart` - Add items to cart with validation
  - `PUT /cart/{id}` - Update cart item quantities
  - `DELETE /cart/{id}` - Remove specific cart items
  - `DELETE /cart` - Clear entire cart
  - `POST /cart/sync` - Sync cart items (React-specific for offline support)
- **Wishlist Management (5 endpoints)**: 
  - `GET /wishlist` - Get user's wishlist
  - `POST /wishlist` - Add products to wishlist
  - `DELETE /wishlist/{id}` - Remove wishlist items
  - `DELETE /wishlist/product/{productId}` - Remove by product ID
  - `POST /wishlist/{id}/move-to-cart` - Move wishlist items to cart
- **Order Management (6 endpoints)**: 
  - `GET /orders` - Get user's order history with pagination
  - `POST /orders` - Create new orders with validation
  - `GET /orders/{orderNumber}` - Get specific order details
  - `POST /orders/{orderNumber}/cancel` - Cancel orders (if allowed)
  - `PATCH /orders/{id}/status` - Update order status (user-limited)
  - `GET /users/{user_id}/orders` - Get orders by user ID (React-specific)
- **Reviews**: Create and manage product reviews

#### Admin Routes (`/api/admin/` + admin auth) - 7 Endpoints
- **Dashboard Management (2 endpoints)**: 
  - `GET /admin/dashboard/stats` - Complete dashboard statistics (revenue, orders, customers, products)
  - `GET /admin/analytics` - Analytics data with time range filtering for charts and reports
- **Product Management (2 endpoints)**: 
  - `GET /admin/products` - Admin product listing with React-compatible response format (products, total, totalPages)
  - `GET /admin/categories` - Categories list for product management (Laptops, Smartphones, Gaming, Audio, Accessories)
- **Order Management (1 endpoint)**: 
  - `GET /admin/orders` - Admin order listing with React-compatible format
  - `PATCH /admin/orders/{id}/status` - Order status updates (React admin service compatible)
- **User Management (2 endpoints)**: 
  - `GET /admin/users` - User administration and role management
  - `GET /admin/customers` - Customer-specific endpoint (users with 'user' role only)

### Email System
- **Order Confirmation**: Sent automatically on order creation
- **Password Reset**: Secure token-based password reset emails
- **Mailtrap Integration**: For development email testing
- **Queue-based Processing**: Asynchronous email delivery
- **Professional Templates**: HTML email templates with styling

### File Upload System
- **Image Management**: Product, category, and profile images
- **Security Validation**: File type, size, and content validation
- **Organized Storage**: Structured storage paths by type
- **Multiple Upload Support**: Single and batch image uploads
- **Image Processing**: Optional resizing and optimization

### Development Patterns
- **Repository Pattern**: Not implemented - uses Eloquent directly
- **API Resources**: For consistent JSON response formatting
- **Form Requests**: For validation and authorization
- **Middleware**: For authentication, CORS, and admin access
- **Mail Classes**: For structured email notifications
- **Database Factories**: For testing and seeding
- **Swagger Annotations**: Complete API documentation

### Testing Setup
- **PHPUnit**: Configured for feature and unit testing
- **SQLite**: In-memory database for fast test execution
- **Factories**: Complete model factories for test data
- **Seeders**: Comprehensive database seeding for development

### Key Configuration Files
- `config/sanctum.php` - API authentication settings
- `config/l5-swagger.php` - API documentation configuration
- `config/mail.php` - Email system configuration
- `config/filesystems.php` - File storage configuration

### React Frontend Integration
**Total API Endpoints: 31** (11 public + 13 protected + 7 admin)

**Complete Integration Features:**
- ✅ **Laravel Sanctum Authentication** - Secure token-based auth with automatic refresh
- ✅ **Real-time Shopping Cart** - Add, update, sync cart items with backend validation
- ✅ **Wishlist Management** - Save favorite products with move-to-cart functionality
- ✅ **Order Processing** - Complete order lifecycle from creation to status updates
- ✅ **Admin Dashboard** - Real dashboard statistics and analytics from database
- ✅ **Product Catalog** - Advanced filtering, search, and related products
- ✅ **Category Navigation** - Hierarchical category tree for navigation
- ✅ **User Profile Management** - Update profiles and change passwords
- ✅ **Role-based Access Control** - Admin/user permissions with middleware protection

**React Service Compatibility:**
- All endpoints return data in formats expected by React services
- Pagination uses React-compatible format (total, totalPages, currentPage)
- Authentication provides user object and token as expected
- Error responses include detailed validation messages
- Mock data fallbacks removed - uses real database data

**Database Requirements:**
- All database tables exist with proper relationships
- Products support images, categories, specifications, and stock management
- Orders include full order items, shipping/billing addresses, and status tracking
- Users support role-based permissions (admin/user)
- Cart and wishlist functionality with user associations

### Important Notes
- **API Documentation**: Always available at `/api/documentation`
- **Admin Seeding**: Ensure admin users are created for testing admin features
- **Email Testing**: Requires Mailtrap configuration in development
- **File Storage**: Run `php artisan storage:link` after setup
- **Queue Processing**: Use `php artisan queue:listen` for email functionality
- **Environment Variables**: Copy `.env.example` to `.env` and configure database/mail settings
- **React Frontend**: Set `VITE_API_BASE_URL=http://localhost:8000/api` in React .env file

### Error Handling
- Comprehensive API error responses with proper HTTP status codes
- Validation errors return detailed field-specific messages
- Authentication errors provide clear unauthorized responses
- File upload errors include specific validation failure reasons
- React-compatible error message formats for frontend integration

### Testing
- **Complete Integration Test**: Run `php test_complete_integration.php` to test all endpoints
- **Admin Panel Test**: Run `php test_admin_endpoints.php` for admin-specific testing
- **Database Seeding**: Use `php artisan db:seed` for sample data
- **API Documentation**: Visit `/api/documentation` for interactive testing