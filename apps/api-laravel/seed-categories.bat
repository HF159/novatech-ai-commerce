@echo off
echo ===============================================
echo SEEDING CATEGORIES DATA
echo ===============================================
echo.

echo 1. Clearing Laravel cache...
php artisan config:clear
php artisan cache:clear

echo.
echo 2. Checking current categories...
php -r "
require 'vendor/autoload.php';
\$app = require 'bootstrap/app.php';
\$kernel = \$app->make(Illuminate\Contracts\Console\Kernel::class);
\$kernel->bootstrap();
\$count = DB::table('categories')->count();
echo 'Current categories in database: ' . \$count . PHP_EOL;
"

echo.
echo 3. Seeding categories...
php artisan db:seed --class=SimpleCategorySeeder

echo.
echo 4. Verifying categories were created...
php -r "
require 'vendor/autoload.php';
\$app = require 'bootstrap/app.php';
\$kernel = \$app->make(Illuminate\Contracts\Console\Kernel::class);
\$kernel->bootstrap();
\$categories = DB::table('categories')->get(['id', 'name', 'is_active']);
echo 'Categories after seeding: ' . \$categories->count() . PHP_EOL;
foreach (\$categories as \$cat) {
    \$status = \$cat->is_active ? '✅' : '❌';
    echo '  ' . \$status . ' ' . \$cat->name . ' (ID: ' . \$cat->id . ')' . PHP_EOL;
}
"

echo.
echo 5. Testing categories API...
curl -s http://localhost:8000/api/categories | php -r "
\$input = file_get_contents('php://stdin');
\$data = json_decode(\$input, true);
if (\$data && isset(\$data)) {
    echo 'API Response: ' . count(\$data) . ' categories found' . PHP_EOL;
    foreach (array_slice(\$data, 0, 3) as \$cat) {
        echo '  - ' . \$cat['name'] . PHP_EOL;
    }
} else {
    echo 'API Error: Invalid response' . PHP_EOL;
}
"

echo.
echo ===============================================
echo SEEDING COMPLETE!
echo ===============================================
echo.
echo Expected categories:
echo   ✅ Laptops
echo   ✅ Smartphones  
echo   ✅ Gaming
echo   ✅ Audio
echo   ✅ Accessories
echo.
echo You can now refresh your React app.
echo Categories should appear in the frontend!
echo.
pause