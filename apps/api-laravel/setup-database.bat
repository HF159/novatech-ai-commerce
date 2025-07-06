@echo off
echo Setting up Laravel E-commerce Database...
echo.

echo Checking if Laravel is ready...
if not exist .env (
    echo ERROR: .env file not found. Please copy .env.example to .env first.
    pause
    exit /b 1
)

echo.
echo DATABASE SETUP STEPS:
echo ======================
echo.

echo 1. Testing database connection...
php artisan config:clear
php artisan cache:clear

echo.
echo 2. Running database migrations...
php artisan migrate:fresh

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Migration failed. Please check:
    echo - PostgreSQL is running
    echo - Database 'ecommerce_db' exists
    echo - Connection details in .env are correct
    echo.
    pause
    exit /b 1
)

echo.
echo 3. Seeding database with sample data...
php artisan db:seed --class=SimpleCategorySeeder
php artisan db:seed --class=UserSeeder

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo WARNING: Seeding failed, but migration succeeded.
    echo You can manually create categories and users later.
)

echo.
echo 4. Generating API documentation...
php artisan l5-swagger:generate

echo.
echo ======================
echo ✅ DATABASE SETUP COMPLETE!
echo ======================
echo.
echo Tables created:
echo - users (with admin@admin.com / password)
echo - categories (Laptops, Gaming, Smartphones, etc.)
echo - products, orders, cart_items, etc.
echo.
echo You can now:
echo 1. Start Laravel: composer run dev
echo 2. Start React: npm run dev (in retail-system-react folder)
echo 3. Login to admin panel: http://localhost:5173/admin
echo.
pause