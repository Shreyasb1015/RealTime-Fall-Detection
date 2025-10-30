# 🚀 Complete Startup Guide - Real-Time Fall Detection BDA Project

## 📋 Prerequisites

Before starting, ensure you have:

1. **Docker Desktop** installed and running
   - Download from: https://www.docker.com/products/docker-desktop
   - Verify installation: `docker --version` and `docker-compose --version`

2. **Python 3.9 or higher** (64-bit)
   - Verify: `python --version`

3. **Git** (optional, for cloning)

4. **At least 4GB of free RAM** for Docker containers

---

## 🐳 Step 1: Start Docker Services (Kafka + Zookeeper + Inference)

Open PowerShell in the project directory (`fall_detection_rt`) and run:

```powershell
# Navigate to project directory
cd c:\code-files\fall_detection_rt

# Start all Docker services in detached mode
docker-compose up -d

# Verify all containers are running
docker-compose ps
```

**Expected Output:**
```
NAME                              STATUS
fall_detection_rt-kafka-1         Up
fall_detection_rt-zookeeper-1     Up
fall_detection_rt-inference-1     Up
fall_detection_rt-streamlit-1     Up
```

**Wait 30-60 seconds** for Kafka to fully initialize before proceeding.

---

## 📦 Step 2: Python Environment Setup (Local Development)

If you want to run the Streamlit UI locally (not in Docker):

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

---

## 📹 Step 3: Prepare Sample Videos

### Option A: Use Your Own Videos

Place your video files in the following structure:

```
fall_detection_rt/
└── data/
    └── videos/
        ├── fall/          # Videos showing fall events
        │   └── video1.mp4
        └── no_fall/       # Videos without falls
            └── video2.mp4
```

### Option B: Download Sample Dataset

```powershell
# Download UR Fall Detection dataset (if script works)
python .\scripts\download_dataset.py --dataset urfd --out .\data\videos
```

**Note:** If download fails, manually add videos to the structure above.

---

## 🚀 Step 4: Start the Application

### Option 1: Using Docker (Recommended)

Everything is already running from Step 1! Just open your browser:

```
http://localhost:8501
```

### Option 2: Running Streamlit Locally

If you prefer to run Streamlit outside Docker:

```powershell
# First, ensure Docker services (Kafka, Zookeeper, Inference) are running
docker-compose up -d kafka zookeeper inference

# Update config.yaml to use localhost instead of kafka
# Change bootstrap_servers from "kafka:9092" to "localhost:9092"

# Run Streamlit locally
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 🎮 Step 5: Using the Application

1. **Select a Video**: Use the sidebar dropdown to choose a dataset video
2. **Start Stream**: Click "Start Stream" button to begin real-time processing
3. **Watch**: 
   - Left side: Video playback frame-by-frame
   - Right side: Real-time fall detection graph
   - Red spikes indicate detected falls
4. **Stop Stream**: Click "Stop Stream" when done
5. **Upload New Video**: Use the expander to upload and retrain the model

---

## 🔧 Troubleshooting

### Issue: Docker containers won't start

```powershell
# Check if ports are already in use
netstat -ano | findstr :9092
netstat -ano | findstr :2181
netstat -ano | findstr :8501

# Stop and remove all containers
docker-compose down

# Restart with fresh setup
docker-compose up -d --build
```

### Issue: Kafka connection errors

```powershell
# Check Kafka logs
docker-compose logs kafka

# Restart Kafka service
docker-compose restart kafka

# Wait 30 seconds, then restart inference
docker-compose restart inference
```

### Issue: No videos showing in dropdown

- Ensure videos are placed in `data/videos/fall/` or `data/videos/no_fall/`
- Check file extensions (must be .mp4, .avi, .mov, or .mkv)
- Restart the Streamlit container or app

### Issue: Graph not updating

- Click "Stop Stream" and then "Start Stream" again
- Check inference service logs: `docker-compose logs inference`
- Ensure model weights exist at `models/weights/latest.pt`

### Issue: Python package errors (local setup)

```powershell
# Reinstall all dependencies
pip install --force-reinstall -r requirements.txt

# If torch installation fails, use CPU version:
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

---

## 🛑 Stopping the Application

```powershell
# Stop all Docker containers
docker-compose down

# Stop and remove volumes (full cleanup)
docker-compose down -v
```

---

## 📊 Monitoring Services

```powershell
# View logs of all services
docker-compose logs -f

# View logs of specific service
docker-compose logs -f streamlit
docker-compose logs -f inference
docker-compose logs -f kafka

# Check resource usage
docker stats
```

---

## 🔄 Rebuilding After Code Changes

```powershell
# Rebuild and restart services
docker-compose up -d --build

# Or rebuild specific service
docker-compose build streamlit
docker-compose up -d streamlit
```

---

## 📝 Quick Command Reference

```powershell
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f

# Restart a service
docker-compose restart <service-name>

# Rebuild after changes
docker-compose up -d --build

# Check status
docker-compose ps

# Access container shell
docker-compose exec streamlit bash
```

---

## 🎯 Default Configuration

- **Kafka Broker**: localhost:9092 (from host), kafka:9092 (from containers)
- **Zookeeper**: localhost:2181
- **Streamlit UI**: http://localhost:8501
- **Frames Topic**: falld.frames
- **Predictions Topic**: falld.predictions
- **Model Weights**: models/weights/latest.pt

---

## 💡 Tips for Best Performance

1. **Use small videos** (< 1 minute) for testing
2. **Close unnecessary applications** to free RAM for Docker
3. **Monitor Docker Desktop** dashboard for resource usage
4. **Use SSD storage** for better I/O performance
5. **Adjust FPS** in stream_video.py if playback is too fast/slow

---

## 📚 Additional Resources

- Docker Compose Docs: https://docs.docker.com/compose/
- Apache Kafka: https://kafka.apache.org/documentation/
- Streamlit Docs: https://docs.streamlit.io/
- PyTorch: https://pytorch.org/docs/stable/index.html

---

## ✅ Health Check

Run this to verify everything is working:

```powershell
# 1. Check Docker containers
docker-compose ps

# 2. Check Kafka topics
docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092

# 3. Open browser to Streamlit
start http://localhost:8501

# 4. Select a video and click "Start Stream"
# You should see video playback and graph updating in real-time
```

---

**🎉 Your Real-Time Fall Detection System is Ready!**
