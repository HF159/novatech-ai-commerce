@echo off
echo Fixing Login Issues...
echo.

echo 1. Checking admin user...
composer run check-admin

echo.
echo 2. Clearing Laravel cache...
php artisan config:clear
php artisan cache:clear
php artisan route:clear

echo.
echo 3. Testing database connection...
composer run check

echo.
echo =======================
echo MANUAL FIXES (if needed):
echo =======================
echo.
echo If admin user still missing:
echo   php artisan db:seed --class=UserSeeder
echo.
echo If migration issues:
echo   php artisan migrate:fresh
echo   php artisan db:seed --class=SimpleCategorySeeder
echo   php artisan db:seed --class=UserSeeder
echo.
echo Standard credentials:
echo   Email: admin@admin.com
echo   Password: password
echo.
pause