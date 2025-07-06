# Laravel E-commerce Backend Startup Script
# PowerShell script to start Laravel server and queue worker

Write-Host "Starting Laravel E-commerce Backend..." -ForegroundColor Green
Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "ERROR: .env file not found. Please copy .env.example to .env first." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Starting Laravel Server and Queue Worker..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Backend will be available at: http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "API Documentation: http://127.0.0.1:8000/api/documentation" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow
Write-Host ""

# Start Laravel server in background
$serverJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    php artisan serve
}

# Start queue worker in background  
$queueJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    php artisan queue:listen --tries=1
}

Write-Host "[SERVER] Starting Laravel development server..." -ForegroundColor Blue
Write-Host "[QUEUE]  Starting queue worker..." -ForegroundColor Magenta

try {
    # Monitor both jobs
    while ($true) {
        # Check if server job is running
        if ($serverJob.State -eq "Failed" -or $serverJob.State -eq "Completed") {
            Write-Host "[SERVER] Server stopped unexpectedly" -ForegroundColor Red
            break
        }
        
        # Check if queue job is running
        if ($queueJob.State -eq "Failed" -or $queueJob.State -eq "Completed") {
            Write-Host "[QUEUE]  Queue worker stopped unexpectedly" -ForegroundColor Red
            break
        }
        
        Start-Sleep -Seconds 1
    }
}
catch {
    Write-Host "Stopping services..." -ForegroundColor Yellow
}
finally {
    # Clean up jobs
    Stop-Job $serverJob -ErrorAction SilentlyContinue
    Stop-Job $queueJob -ErrorAction SilentlyContinue
    Remove-Job $serverJob -ErrorAction SilentlyContinue
    Remove-Job $queueJob -ErrorAction SilentlyContinue
    Write-Host "All services stopped." -ForegroundColor Green
}