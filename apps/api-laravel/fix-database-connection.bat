@echo off
echo ===============================================
echo DATABASE CONNECTION TROUBLESHOOTING
echo ===============================================
echo.

echo 1. Checking .env configuration...
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env first
    pause
    exit /b 1
)

echo Current database configuration:
type .env | findstr DB_
echo.

echo 2. Testing database connection...
php artisan config:clear
php -r "
try {
    require 'vendor/autoload.php';
    \$app = require 'bootstrap/app.php';
    \$kernel = \$app->make(Illuminate\Contracts\Console\Kernel::class);
    \$kernel->bootstrap();
    DB::connection()->getPdo();
    echo 'SUCCESS: Database connection works!\n';
} catch (Exception \$e) {
    echo 'ERROR: ' . \$e->getMessage() . '\n';
    echo 'Connection failed.\n';
}"

echo.
echo ===============================================
echo COMMON SOLUTIONS:
echo ===============================================
echo.
echo If PostgreSQL is not running:
echo   1. Start PostgreSQL service
echo   2. Check if port 5432 is available
echo.
echo If database 'ecommerce_db' doesn't exist:
echo   1. Open pgAdmin
echo   2. Create database: ecommerce_db
echo.
echo If credentials are wrong:
echo   1. Check PostgreSQL username/password
echo   2. Update .env file with correct credentials
echo.
echo Alternative: Use SQLite (simpler setup):
echo   1. Change DB_CONNECTION=sqlite in .env
echo   2. Remove other DB_ lines
echo   3. Run: php artisan migrate:fresh --seed
echo.
pause