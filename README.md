# 🔴 Real-Time Fall Detection Big Data System

An end-to-end real-time fall detection system using Apache Kafka + Zookeeper for streaming, a deep learning model (PyTorch CNN+LSTM) for inference, and a Streamlit dashboard for live visualization and retraining.

## ✨ Features

### Core Functionality
- **Real-time Streaming**: Frame-by-frame video streaming via Apache Kafka
- **Deep Learning**: CNN + LSTM model for fall vs no-fall classification
- **Live Visualization**: Real-time video playback and prediction graphs
- **Auto-Retraining**: Upload new videos and trigger background model fine-tuning
- **Automatic Reload**: Inference service auto-reloads updated model weights

### Streamlit Dashboard Features
- 📹 **Video Player**: Real-time video playback with frame-by-frame streaming
- 📊 **Live Graph**: Dynamic prediction graph with fall detection spikes
- 📈 **Metrics Dashboard**: 
  - Total frames processed
  - Falls detected count
  - Real-time FPS
  - Average confidence scores
- 🎨 **Modern UI**: Professional gradient theme with intuitive controls
- 🔄 **Seamless Switching**: Switch between videos without graph corruption
- 📤 **Upload & Train**: Upload new labeled videos for model retraining


## 🚀 Quick Start (Windows PowerShell)

### Prerequisites
- **Python 3.9+** (64-bit recommended)
- **Docker Desktop** (running)
- **Git** (optional)
- **4GB+ RAM** for Docker containers

### One-Command Start

```powershell
# Navigate to project directory
cd c:\code-files\fall_detection_rt

# Run the quick start script
.\start.ps1
```

The script will:
1. ✓ Check Docker installation
2. ✓ Verify configuration files
3. ✓ Check for video files
4. ✓ Start all Docker services (Kafka, Zookeeper, Inference, Streamlit)
5. ✓ Open browser to http://localhost:8501

### Manual Start

#### 1. Start Docker Services

```powershell
docker-compose up -d
```

Wait 30-60 seconds for Kafka to initialize.

#### 2. Verify Services

```powershell
docker-compose ps
```

Expected output:
```
NAME                              STATUS
fall_detection_rt-kafka-1         Up
fall_detection_rt-zookeeper-1     Up
fall_detection_rt-inference-1     Up
fall_detection_rt-streamlit-1     Up
```

#### 3. Add Sample Videos

Place your videos in this structure:

```
fall_detection_rt/
└── data/
    └── videos/
        ├── fall/          # Videos showing fall events
        │   └── video1.mp4
        └── no_fall/       # Videos without falls
            └── video2.mp4
```

Or download a sample dataset:

```powershell
python .\scripts\download_dataset.py --dataset urfd --out .\data\videos
```

#### 4. Access the Dashboard

Open your browser to: **http://localhost:8501**

### Using the Application

1. **Select Video**: Choose a video from the dropdown in the sidebar
2. **Start Stream**: Click the "▶️ Start Stream" button
3. **Watch Live**: 
   - Left side: Real-time video playback
   - Right side: Dynamic fall detection graph
   - Top metrics: Frames, falls, FPS, and confidence
4. **Stop Stream**: Click "⏹️ Stop Stream" when finished
5. **Upload Videos**: Use the expander to upload new videos for retraining

### Stopping Services

```powershell
# Stop all services
.\stop.ps1

# OR manually
docker-compose down
```


## 🛠️ Architecture

### System Components

```
┌─────────────────┐       ┌──────────────┐       ┌─────────────────┐
│  Video Stream   │──────▶│    Kafka     │──────▶│   Inference     │
│   (Producer)    │       │   Broker     │       │   Service       │
└─────────────────┘       └──────────────┘       └─────────────────┘
                                 │                         │
                                 │                         ▼
                          ┌──────▼──────┐         ┌──────────────┐
                          │  Streamlit  │◀────────│  Predictions │
                          │     UI      │         │    Topic     │
                          └─────────────┘         └──────────────┘
```

### Kafka Topics
- **`falld.frames`**: Video frame streaming
- **`falld.predictions`**: Model inference results

### Docker Services
- **Zookeeper**: Kafka coordination (port 2181)
- **Kafka**: Message broker (port 9092)
- **Inference**: Deep learning model consumer
- **Streamlit**: Web UI dashboard (port 8501)

## 🔧 Configuration

Edit `config.yaml` to customize:

```yaml
kafka:
  bootstrap_servers: "localhost:9092"  # Kafka broker address
  frames_topic: "falld.frames"
  predictions_topic: "falld.predictions"

model:
  weights_path: "models/weights/latest.pt"
  device: "auto"  # "cpu", "cuda", or "auto"
  window_size: 8  # Frames in sliding window
  image_size: [112, 112]  # Width x Height
  thresholds:
    fall_prob: 0.6  # Detection threshold

training:
  epochs: 3
  batch_size: 4
  lr: 1e-4
  num_workers: 2
```

## 📁 Project Structure

```
fall_detection_rt/
├── app.py                    # Streamlit UI (main)
├── consumer_infer.py         # Inference service
├── stream_video.py           # Video producer
├── kafka_utils.py            # Kafka wrappers
├── config.yaml               # Configuration
├── docker-compose.yml        # Docker orchestration
├── Dockerfile                # Container image
├── requirements.txt          # Python dependencies
├── start.ps1                 # Quick start script
├── stop.ps1                  # Quick stop script
├── STARTUP_GUIDE.md          # Detailed guide
├── models/
│   ├── model.py             # CNN + LSTM architecture
│   ├── inference.py         # Sliding window inference
│   ├── train.py             # Training script
│   ├── dataset.py           # Video dataset loader
│   └── weights/
│       └── latest.pt        # Model weights
├── data/
│   ├── videos/              # Dataset videos
│   │   ├── fall/           # Fall event videos
│   │   └── no_fall/        # Non-fall videos
│   └── user_videos/        # User uploaded videos
├── scripts/
│   └── download_dataset.py  # Dataset downloader
└── utils/
    └── video_io.py          # Video I/O utilities
```

## 🐛 Bug Fixes & Improvements

### Fixed Issues
✅ **Graph not clearing between videos**: Session state now properly resets when switching videos  
✅ **Blank screen on second video**: Properly terminates old streams and reinitializes consumers  
✅ **Graph data accumulation**: Clears deques and metrics before starting new stream  
✅ **Thread cleanup**: Properly stops background threads and producer processes  
✅ **Duplicate predictions**: Checks frame indices to avoid duplicate graph points  

### UI Improvements
✨ **Professional Theme**: Gradient headers and modern styling  
✨ **Status Indicators**: Clear visual feedback for streaming status  
✨ **Metrics Dashboard**: Real-time FPS, fall count, and confidence  
✨ **Better Layout**: Organized sidebar with clear sections  
✨ **Interactive Graph**: Threshold lines, hover info, and fall markers  
✨ **Disabled States**: Buttons disabled when actions not available  

## 🔍 Troubleshooting

### Docker Issues

**Containers won't start**
```powershell
# Check port conflicts
netstat -ano | findstr :9092
netstat -ano | findstr :2181
netstat -ano | findstr :8501

# Clean restart
docker-compose down -v
docker-compose up -d --build
```

**Kafka connection errors**
```powershell
# Check Kafka logs
docker-compose logs kafka

# Restart services in order
docker-compose restart zookeeper
Start-Sleep -Seconds 5
docker-compose restart kafka
Start-Sleep -Seconds 10
docker-compose restart inference
docker-compose restart streamlit
```

### Application Issues

**No videos in dropdown**
- Ensure videos are in `data/videos/fall/` or `data/videos/no_fall/`
- Supported formats: .mp4, .avi, .mov, .mkv
- Restart Streamlit: `docker-compose restart streamlit`

**Graph not updating**
- Click "Stop Stream" then "Start Stream"
- Check inference logs: `docker-compose logs inference`
- Verify model weights exist: `models/weights/latest.pt`

**Blank screen after starting stream**
- Wait 2-3 seconds for Kafka to process messages
- Check producer process is running
- Verify no port conflicts

**Python package errors (local setup)**
```powershell
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# For CPU-only torch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### Performance Issues

**Slow streaming**
- Reduce video resolution in `config.yaml` (image_size)
- Decrease FPS in `stream_video.py`
- Close other Docker containers to free RAM

**High CPU usage**
- Use GPU if available (set `device: "cuda"` in config.yaml)
- Reduce window_size in config.yaml
- Lower video quality

## 📊 Monitoring & Logs

```powershell
# View all logs in real-time
docker-compose logs -f

# View specific service logs
docker-compose logs -f streamlit
docker-compose logs -f inference
docker-compose logs -f kafka

# Check container resource usage
docker stats

# Check Kafka topics
docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092

# Check consumer groups
docker-compose exec kafka kafka-consumer-groups --list --bootstrap-server localhost:9092
```

## 🔄 Development Workflow

### Making Code Changes

```powershell
# 1. Edit your code (e.g., app.py, consumer_infer.py)

# 2. Rebuild and restart affected services
docker-compose up -d --build streamlit

# OR rebuild everything
docker-compose up -d --build

# 3. View logs to verify changes
docker-compose logs -f streamlit
```

### Local Development (outside Docker)

```powershell
# 1. Ensure Kafka is running in Docker
docker-compose up -d zookeeper kafka inference

# 2. Update config.yaml
# Change bootstrap_servers from "kafka:9092" to "localhost:9092"

# 3. Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run Streamlit locally
streamlit run app.py
```

## 📚 API Reference

### Kafka Message Formats

**FrameMessage** (falld.frames)
```json
{
  "video_id": "video1",
  "frame_index": 42,
  "image_b64": "base64_encoded_jpeg",
  "fps": 25.0,
  "width": 640,
  "height": 480,
  "ts_ms": 1698765432000
}
```

**PredictionMessage** (falld.predictions)
```json
{
  "video_id": "video1",
  "frame_index": 42,
  "ts_ms": 1698765432001,
  "prob_fall": 0.85,
  "prob_no_fall": 0.15,
  "is_fall": true
}
```

## 🎯 Command Reference

```powershell
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# Stop and remove volumes
docker-compose down -v

# View status
docker-compose ps

# View logs
docker-compose logs -f [service_name]

# Restart a service
docker-compose restart [service_name]

# Rebuild after code changes
docker-compose up -d --build [service_name]

# Access container shell
docker-compose exec streamlit bash

# Scale inference workers (if needed)
docker-compose up -d --scale inference=3

# Remove all containers and images
docker-compose down --rmi all -v
```

## 💡 Performance Tips

1. **Use small videos** (< 1 minute) for initial testing
2. **Monitor Docker Desktop** dashboard for resource usage
3. **Close unnecessary applications** to free RAM
4. **Use SSD storage** for better I/O performance
5. **Adjust FPS** in stream_video.py if playback is too fast/slow
6. **Enable GPU** if available for faster inference
7. **Batch predictions** for higher throughput
8. **Use smaller image sizes** (e.g., 96x96) for faster processing

## 🎓 Use Cases

- **Healthcare Facilities**: Monitor elderly patients for fall events
- **Smart Homes**: Real-time fall detection for assisted living
- **Research**: Study fall patterns and prevention
- **Security**: Automated incident detection in monitored areas
- **Rehabilitation**: Track patient recovery and mobility

## 📖 Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Apache Kafka Guide](https://kafka.apache.org/documentation/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [PyTorch Tutorials](https://pytorch.org/tutorials/)
- [OpenCV Documentation](https://docs.opencv.org/)

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is provided for educational purposes. Check original dataset licenses before redistribution.

## ⚠️ Important Notes

- **Privacy**: Ensure compliance with privacy laws when using video surveillance
- **Accuracy**: Model performance depends on training data quality
- **Latency**: Real-time detection has ~100-500ms latency depending on hardware
- **Resources**: Requires adequate RAM and CPU/GPU for smooth operation

## ✅ Health Check Checklist

Before reporting issues, verify:

- [ ] Docker Desktop is running
- [ ] All containers are up: `docker-compose ps`
- [ ] Kafka topics exist: `docker-compose exec kafka kafka-topics --list --bootstrap-server localhost:9092`
- [ ] Videos exist in `data/videos/fall/` or `data/videos/no_fall/`
- [ ] Model weights exist at `models/weights/latest.pt`
- [ ] Port 8501 is not in use by another application
- [ ] Browser can access http://localhost:8501
- [ ] No firewall blocking Docker containers

---

**🎉 Your Real-Time Fall Detection System is Ready!**

For detailed setup instructions, see [STARTUP_GUIDE.md](STARTUP_GUIDE.md)

