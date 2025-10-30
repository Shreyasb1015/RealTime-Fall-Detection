# Stop Script for Real-Time Fall Detection System
# Run this in PowerShell: .\stop.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Real-Time Fall Detection System" -ForegroundColor Cyan
Write-Host "  Stop Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Stopping all Docker services..." -ForegroundColor Yellow
docker-compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "[SUCCESS] All services stopped successfully" -ForegroundColor Green
    Write-Host ""
    Write-Host "To restart, run: .\start.ps1" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "[ERROR] Failed to stop services" -ForegroundColor Red
    Write-Host "Try manually: docker-compose down -v" -ForegroundColor Yellow
}
