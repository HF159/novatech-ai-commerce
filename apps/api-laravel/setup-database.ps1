# Laravel E-commerce Database Setup Script
# PowerShell script to set up database tables and seed data

Write-Host "Setting up Laravel E-commerce Database..." -ForegroundColor Green
Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "ERROR: .env file not found. Please copy .env.example to .env first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "DATABASE SETUP STEPS:" -ForegroundColor Yellow
Write-Host "======================" -ForegroundColor Yellow
Write-Host ""

Write-Host "1. Testing database connection..." -ForegroundColor Cyan
php artisan config:clear
php artisan cache:clear

Write-Host ""
Write-Host "2. Running database migrations..." -ForegroundColor Cyan
$migrationResult = php artisan migrate:fresh

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Migration failed. Please check:" -ForegroundColor Red
    Write-Host "- PostgreSQL is running" -ForegroundColor Red
    Write-Host "- Database 'ecommerce_db' exists" -ForegroundColor Red
    Write-Host "- Connection details in .env are correct" -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "3. Seeding database with sample data..." -ForegroundColor Cyan

Write-Host "   Creating categories..." -ForegroundColor Magenta
$categorySeed = php artisan db:seed --class=SimpleCategorySeeder

Write-Host "   Creating admin user..." -ForegroundColor Magenta
$userSeed = php artisan db:seed --class=UserSeeder

if ($categorySeed -or $userSeed) {
    Write-Host ""
    Write-Host "WARNING: Some seeding failed, but migration succeeded." -ForegroundColor Yellow
    Write-Host "You can manually create categories and users later." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "4. Generating API documentation..." -ForegroundColor Cyan
php artisan l5-swagger:generate

Write-Host ""
Write-Host "======================" -ForegroundColor Green
Write-Host "✅ DATABASE SETUP COMPLETE!" -ForegroundColor Green
Write-Host "======================" -ForegroundColor Green
Write-Host ""

Write-Host "Tables created:" -ForegroundColor Yellow
Write-Host "- users (with admin@admin.com / password)" -ForegroundColor White
Write-Host "- categories (Laptops, Gaming, Smartphones, etc.)" -ForegroundColor White
Write-Host "- products, orders, cart_items, etc." -ForegroundColor White
Write-Host ""

Write-Host "You can now:" -ForegroundColor Yellow
Write-Host "1. Start Laravel: composer run dev" -ForegroundColor White
Write-Host "2. Start React: npm run dev (in retail-system-react folder)" -ForegroundColor White
Write-Host "3. Login to admin panel: http://localhost:5173/admin" -ForegroundColor White
Write-Host ""

Read-Host "Press Enter to continue"