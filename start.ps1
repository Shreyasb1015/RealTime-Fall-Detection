# Quick Start Script for Real-Time Fall Detection System
# Run this in PowerShell: .\start.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Real-Time Fall Detection System" -ForegroundColor Cyan
Write-Host "  Quick Start Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "[1/5] Checking Docker..." -ForegroundColor Yellow
try {
    $dockerStatus = docker info 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Docker is running" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Docker is not running" -ForegroundColor Red
        Write-Host "Please start Docker Desktop and try again" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "[ERROR] Docker is not installed" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from https://www.docker.com/products/docker-desktop" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check if docker-compose.yml exists
Write-Host "[2/5] Checking configuration..." -ForegroundColor Yellow
if (Test-Path "docker-compose.yml") {
    Write-Host "[OK] docker-compose.yml found" -ForegroundColor Green
} else {
    Write-Host "[ERROR] docker-compose.yml not found" -ForegroundColor Red
    Write-Host "Please run this script from the fall_detection_rt directory" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check if data/videos directory exists and has videos
Write-Host "[3/5] Checking video files..." -ForegroundColor Yellow
if (Test-Path "data\videos") {
    $videoCount = (Get-ChildItem -Path "data\videos" -Recurse -Include *.mp4,*.avi,*.mov,*.mkv -ErrorAction SilentlyContinue).Count
    if ($videoCount -gt 0) {
        Write-Host "[OK] Found $videoCount video file(s)" -ForegroundColor Green
    } else {
        Write-Host "[WARNING] No video files found in data/videos/" -ForegroundColor Yellow
        Write-Host "  Please add videos to data/videos/fall/ or data/videos/no_fall/" -ForegroundColor Yellow
    }
} else {
    Write-Host "[WARNING] data/videos directory not found" -ForegroundColor Yellow
    Write-Host "  Creating directory structure..." -ForegroundColor Yellow
    New-Item -Path "data\videos\fall" -ItemType Directory -Force | Out-Null
    New-Item -Path "data\videos\no_fall" -ItemType Directory -Force | Out-Null
    Write-Host "[OK] Created data/videos/ directories" -ForegroundColor Green
    Write-Host "  Please add sample videos before starting" -ForegroundColor Yellow
}

Write-Host ""

# Start Docker Compose services
Write-Host "[4/5] Starting Docker services..." -ForegroundColor Yellow
Write-Host "This may take 30-60 seconds on first run..." -ForegroundColor Cyan

docker-compose up -d

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Docker services started successfully" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Failed to start Docker services" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Wait for services to be ready
Write-Host "[5/5] Waiting for services to initialize..." -ForegroundColor Yellow
Write-Host "Waiting 10 seconds for Kafka to be ready..." -ForegroundColor Cyan
Start-Sleep -Seconds 10

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Services Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Open your browser to: http://localhost:8501" -ForegroundColor White
Write-Host "2. Select a video from the dropdown" -ForegroundColor White
Write-Host "3. Click 'Start Stream' to begin detection" -ForegroundColor White
Write-Host ""
Write-Host "Commands:" -ForegroundColor Cyan
Write-Host "  View logs:        docker-compose logs -f" -ForegroundColor White
Write-Host "  Stop services:    docker-compose down" -ForegroundColor White
Write-Host "  Restart:          docker-compose restart" -ForegroundColor White
Write-Host ""
Write-Host "Opening browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
Start-Process "http://localhost:8501"

Write-Host ""
Write-Host "[SUCCESS] All done! Happy detecting!" -ForegroundColor Green
