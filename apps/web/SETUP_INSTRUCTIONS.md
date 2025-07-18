# Laravel Backend Setup Instructions

## Problem Identified
The React frontend is trying to connect to `http://localhost:8000/api` but the Laravel backend is not running.

## Quick Solution Steps

### 1. Start Laravel Backend
Navigate to the Laravel project directory and start the server:

```bash
cd /mnt/c/Projects/laravel-ecomm-main
php artisan serve --port=8000
```

### 2. Alternative: Use Laravel Sail (if Docker is available)
```bash
cd /mnt/c/Projects/laravel-ecomm-main
./vendor/bin/sail up -d
```

### 3. Alternative: Use the provided composer script
```bash
cd /mnt/c/Projects/laravel-ecomm-main
composer run dev
```

## Verify Backend is Running

Test if the backend is responding:
```bash
curl http://localhost:8000/api/products
```

## Database Setup (if needed)

If you need to set up the database:
```bash
cd /mnt/c/Projects/laravel-ecomm-main
php artisan migrate:fresh --seed
```

## Test Order Creation

Once the backend is running, the checkout process should work:

1. **Add items to cart in React frontend**
2. **Click "Proceed to Checkout"**
3. **Fill out customer information**
4. **Click "Place Order"**

The order will be:
- Synced to Laravel backend
- Created in the database
- Visible in the admin panel

## API Endpoints Being Used

The React frontend calls these endpoints:
- `POST /api/cart/sync` - Sync cart items
- `POST /api/orders` - Create order
- `GET /api/admin/orders` - View orders in admin

## Expected Data Flow

1. React cart items → Laravel cart sync
2. Laravel validates cart items
3. Laravel creates order from cart
4. Order appears in admin panel
5. React cart is cleared

## Troubleshooting

- **Port 8000 in use**: Use `php artisan serve --port=8001` and update React .env
- **AI Service Port**: FastAPI AI service runs on port 8003
- **Database connection**: Check Laravel .env file
- **CORS issues**: Check Laravel cors.php config
- **Authentication**: Ensure user is logged in before checkout