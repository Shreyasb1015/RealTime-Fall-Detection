# 🚀 Complete Commands to Start BDA Fall Detection Project

## Table of Contents
1. [Prerequisites Check](#prerequisites-check)
2. [Initial Setup](#initial-setup)
3. [Starting Services](#starting-services)
4. [Verification](#verification)
5. [Usage](#usage)
6. [Stopping Services](#stopping-services)
7. [Troubleshooting Commands](#troubleshooting-commands)

---

## Prerequisites Check

### Check Docker Installation
```powershell
# Check if Docker is installed
docker --version

# Expected output: Docker version 24.x.x or higher
```

### Check Docker Compose
```powershell
# Check Docker Compose version
docker-compose --version

# Expected output: Docker Compose version v2.x.x or higher
```

### Check Python Installation
```powershell
# Check Python version
python --version

# Expected output: Python 3.9.x or higher
```

### Check Docker is Running
```powershell
# Test Docker is running
docker info

# If this fails, start Docker Desktop first
```

---

## Initial Setup

### Navigate to Project Directory
```powershell
cd c:\code-files\fall_detection_rt
```

### Verify Project Files
```powershell
# List project files
dir

# Ensure these files exist:
# - docker-compose.yml
# - Dockerfile
# - app.py
# - config.yaml
# - requirements.txt
```

### Create Data Directories
```powershell
# Create video directories if they don't exist
New-Item -Path "data\videos\fall" -ItemType Directory -Force
New-Item -Path "data\videos\no_fall" -ItemType Directory -Force
New-Item -Path "data\user_videos\fall" -ItemType Directory -Force
New-Item -Path "data\user_videos\no_fall" -ItemType Directory -Force
New-Item -Path "models\weights" -ItemType Directory -Force
```

---

## Starting Services

### Method 1: Quick Start (Recommended)
```powershell
# Run the automated start script
.\start.ps1

# This will:
# 1. Check prerequisites
# 2. Start all Docker services
# 3. Wait for initialization
# 4. Open browser to http://localhost:8501
```

### Method 2: Manual Start

#### Step 1: Pull Docker Images (First time only)
```powershell
docker-compose pull
```

#### Step 2: Build Custom Images
```powershell
docker-compose build
```

#### Step 3: Start All Services
```powershell
# Start in detached mode (background)
docker-compose up -d

# OR start with logs visible (foreground)
docker-compose up
```

#### Step 4: Wait for Services
```powershell
# Wait 30 seconds for Kafka to initialize
Start-Sleep -Seconds 30
```

---

## Verification

### Check All Containers are Running
```powershell
docker-compose ps

# Expected output - all services should show "Up":
# NAME                              STATUS
# fall_detection_rt-kafka-1         Up
# fall_detection_rt-zookeeper-1     Up
# fall_detection_rt-inference-1     Up
# fall_detection_rt-streamlit-1     Up
```

### Check Container Health
```powershell
# View container details
docker ps

# Check specific container logs
docker-compose logs kafka
docker-compose logs streamlit
docker-compose logs inference
```

### Verify Kafka Topics
```powershell
# List Kafka topics (should show falld.frames and falld.predictions)
docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Test Streamlit UI
```powershell
# Open browser to Streamlit
start http://localhost:8501

# OR use curl to test
curl http://localhost:8501
```

### Check Ports are Open
```powershell
# Check if ports are listening
netstat -ano | findstr :8501  # Streamlit
netstat -ano | findstr :9092  # Kafka
netstat -ano | findstr :2181  # Zookeeper
```

---

## Usage

### Access the Application
```powershell
# Open in default browser
start http://localhost:8501
```

### Monitor Logs in Real-Time
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f streamlit
docker-compose logs -f inference
docker-compose logs -f kafka
docker-compose logs -f zookeeper
```

### Check Resource Usage
```powershell
# Real-time container stats
docker stats

# Detailed container info
docker-compose top
```

---

## Stopping Services

### Method 1: Quick Stop
```powershell
# Run stop script
.\stop.ps1
```

### Method 2: Manual Stop

#### Stop Services (Keep Data)
```powershell
# Stop all services
docker-compose down

# This stops and removes containers but keeps volumes
```

#### Stop Services (Remove Everything)
```powershell
# Stop and remove all containers, networks, and volumes
docker-compose down -v

# Warning: This deletes all Kafka topics and data!
```

#### Stop Individual Service
```powershell
# Stop specific service
docker-compose stop streamlit

# Start it again
docker-compose start streamlit
```

---

## Troubleshooting Commands

### Restart Services

#### Restart All Services
```powershell
docker-compose restart
```

#### Restart Individual Service
```powershell
docker-compose restart streamlit
docker-compose restart inference
docker-compose restart kafka
docker-compose restart zookeeper
```

#### Restart in Specific Order (for Kafka issues)
```powershell
docker-compose restart zookeeper
Start-Sleep -Seconds 5
docker-compose restart kafka
Start-Sleep -Seconds 15
docker-compose restart inference
docker-compose restart streamlit
```

### Rebuild Services

#### Rebuild All Services
```powershell
# Stop services
docker-compose down

# Rebuild images
docker-compose build --no-cache

# Start services
docker-compose up -d
```

#### Rebuild and Restart Specific Service
```powershell
# Rebuild and restart Streamlit only
docker-compose up -d --build streamlit
```

### View Detailed Logs

#### Last 100 Lines
```powershell
docker-compose logs --tail=100 streamlit
```

#### Logs Since Specific Time
```powershell
docker-compose logs --since 2024-10-27T10:00:00 streamlit
```

#### Follow Logs with Timestamps
```powershell
docker-compose logs -f -t streamlit
```

### Clean Up Docker

#### Remove Stopped Containers
```powershell
docker container prune -f
```

#### Remove Unused Images
```powershell
docker image prune -a -f
```

#### Remove Unused Volumes
```powershell
docker volume prune -f
```

#### Complete Docker Cleanup
```powershell
# Remove all project containers, volumes, and networks
docker-compose down -v --rmi all

# Remove all Docker system resources (WARNING: affects all Docker projects!)
docker system prune -a --volumes -f
```

### Debug Container Issues

#### Access Container Shell
```powershell
# Access Streamlit container
docker-compose exec streamlit bash

# Access Inference container
docker-compose exec inference bash

# Access Kafka container
docker-compose exec kafka bash
```

#### Run Commands in Container
```powershell
# Check Python packages in Streamlit container
docker-compose exec streamlit pip list

# Check file structure
docker-compose exec streamlit ls -la

# Check Python version
docker-compose exec streamlit python --version
```

#### Inspect Container
```powershell
# Get detailed container information
docker inspect fall_detection_rt-streamlit-1

# Get container IP address
docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' fall_detection_rt-streamlit-1
```

### Kafka Debugging

#### List Kafka Topics
```powershell
docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092
```

#### Describe Kafka Topic
```powershell
docker-compose exec kafka kafka-topics --describe --topic falld.frames --bootstrap-server localhost:9092
docker-compose exec kafka kafka-topics --describe --topic falld.predictions --bootstrap-server localhost:9092
```

#### View Kafka Messages
```powershell
# Consume frames topic from beginning
docker-compose exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic falld.frames --from-beginning --max-messages 10

# Consume predictions topic
docker-compose exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic falld.predictions --from-beginning --max-messages 10
```

#### List Consumer Groups
```powershell
docker-compose exec kafka kafka-consumer-groups --list --bootstrap-server localhost:9092
```

#### Check Consumer Group Status
```powershell
docker-compose exec kafka kafka-consumer-groups --describe --group falld-infer --bootstrap-server localhost:9092
docker-compose exec kafka kafka-consumer-groups --describe --group falld-ui --bootstrap-server localhost:9092
```

#### Delete Kafka Topic (reset)
```powershell
docker-compose exec kafka kafka-topics --delete --topic falld.frames --bootstrap-server localhost:9092
docker-compose exec kafka kafka-topics --delete --topic falld.predictions --bootstrap-server localhost:9092
```

### Network Issues

#### Check Docker Network
```powershell
# List Docker networks
docker network ls

# Inspect project network
docker network inspect fall_detection_rt_default
```

#### Test Connectivity Between Containers
```powershell
# Ping Kafka from Streamlit container
docker-compose exec streamlit ping -c 3 kafka

# Test Kafka connection
docker-compose exec streamlit nc -zv kafka 9092
```

### Port Conflicts

#### Find Process Using Port
```powershell
# Find what's using port 8501
netstat -ano | findstr :8501

# Kill process by PID (if needed)
# taskkill /PID <PID> /F
```

#### Use Different Ports
Edit `docker-compose.yml` to change port mappings:
```yaml
streamlit:
  ports:
    - "8502:8501"  # Change 8502 to any available port
```

---

## Advanced Commands

### Scale Inference Workers
```powershell
# Run 3 inference workers for parallel processing
docker-compose up -d --scale inference=3

# Check scaled instances
docker-compose ps
```

### Export Container Logs to File
```powershell
# Export all logs
docker-compose logs > logs.txt

# Export specific service logs
docker-compose logs streamlit > streamlit_logs.txt
```

### Backup Data
```powershell
# Backup videos
Copy-Item -Path "data" -Destination "data_backup_$(Get-Date -Format 'yyyyMMdd')" -Recurse

# Backup model weights
Copy-Item -Path "models\weights" -Destination "models\weights_backup_$(Get-Date -Format 'yyyyMMdd')" -Recurse
```

### Check Disk Space
```powershell
# Check Docker disk usage
docker system df

# Detailed breakdown
docker system df -v
```

---

## Quick Command Reference

```powershell
# ========== START ==========
.\start.ps1                          # Quick start
docker-compose up -d                 # Manual start

# ========== STOP ==========
.\stop.ps1                           # Quick stop
docker-compose down                  # Manual stop
docker-compose down -v               # Stop + remove data

# ========== MONITOR ==========
docker-compose ps                    # Check status
docker-compose logs -f               # View logs
docker stats                         # Resource usage

# ========== RESTART ==========
docker-compose restart               # Restart all
docker-compose restart streamlit     # Restart one

# ========== REBUILD ==========
docker-compose up -d --build         # Rebuild and start
docker-compose build --no-cache      # Clean rebuild

# ========== ACCESS ==========
start http://localhost:8501          # Open UI
docker-compose exec streamlit bash   # Access shell

# ========== CLEAN ==========
docker-compose down -v --rmi all     # Remove everything
docker system prune -a --volumes -f  # Clean Docker system
```

---

## Summary: Step-by-Step First Time Setup

```powershell
# 1. Navigate to project
cd c:\code-files\fall_detection_rt

# 2. Verify Docker is running
docker info

# 3. Create directories
New-Item -Path "data\videos\fall" -ItemType Directory -Force
New-Item -Path "data\videos\no_fall" -ItemType Directory -Force

# 4. Add sample videos to data\videos\fall\ and data\videos\no_fall\

# 5. Start services
docker-compose up -d

# 6. Wait for initialization
Start-Sleep -Seconds 30

# 7. Verify services
docker-compose ps

# 8. Check logs
docker-compose logs -f

# 9. Open application
start http://localhost:8501

# 10. Use the application:
#     - Select video from dropdown
#     - Click "Start Stream"
#     - Watch real-time detection
#     - Click "Stop Stream" when done
```

---

**🎉 You're all set! Enjoy your Real-Time Fall Detection System!**
