@echo off
echo ===============================================
echo SWITCHING TO SQLITE (SIMPLER DATABASE)
echo ===============================================
echo.

echo This will switch from PostgreSQL to SQLite for easier setup.
echo SQLite requires no server installation.
echo.
set /p choice="Continue? (y/n): "
if /i "%choice%" neq "y" exit /b 0

echo.
echo 1. Backing up current .env...
copy .env .env.backup

echo.
echo 2. Updating .env for SQLite...
powershell -Command "(Get-Content .env) -replace 'DB_CONNECTION=pgsql', 'DB_CONNECTION=sqlite' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'DB_HOST=.*', '# DB_HOST=127.0.0.1' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'DB_PORT=.*', '# DB_PORT=5432' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'DB_DATABASE=.*', 'DB_DATABASE=database/database.sqlite' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'DB_USERNAME=.*', '# DB_USERNAME=postgres' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'DB_PASSWORD=.*', '# DB_PASSWORD=asd1234' | Set-Content .env"

echo.
echo 3. Creating SQLite database file...
if not exist database mkdir database
if not exist database\database.sqlite echo. > database\database.sqlite

echo.
echo 4. Clearing Laravel cache...
php artisan config:clear
php artisan cache:clear

echo.
echo 5. Running migrations and seeding...
php artisan migrate:fresh
php artisan db:seed --class=SimpleCategorySeeder
php artisan db:seed --class=UserSeeder

echo.
echo ===============================================
echo SQLITE SETUP COMPLETE!
echo ===============================================
echo.
echo Database: SQLite (database/database.sqlite)
echo Admin login: admin@admin.com / password
echo.
echo You can now start Laravel:
echo   composer run dev
echo.
echo To revert to PostgreSQL:
echo   copy .env.backup .env
echo   php artisan config:clear
echo.
pause