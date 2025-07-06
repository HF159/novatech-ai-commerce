@echo off
echo Starting Laravel E-commerce Backend...
echo.

echo Checking if Laravel is ready...
if not exist .env (
    echo ERROR: .env file not found. Please copy .env.example to .env first.
    pause
    exit /b 1
)

echo Starting Laravel Server...
echo.
echo Backend will be available at: http://127.0.0.1:8000
echo API Documentation: http://127.0.0.1:8000/api/documentation
echo.
echo Note: For queue worker, run 'php artisan queue:listen' in another terminal
echo Press Ctrl+C to stop the server
echo.

composer run dev