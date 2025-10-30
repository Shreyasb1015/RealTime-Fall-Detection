# 🎯 Quick Reference Card - Fall Detection System

## 🚀 Quick Start (3 Steps)

```powershell
# 1. Navigate to project
cd c:\code-files\fall_detection_rt

# 2. Start everything
.\start.ps1

# 3. Open browser (auto-opens)
# http://localhost:8501
```

---

## 📋 Essential Commands

### Start & Stop
```powershell
.\start.ps1                    # Start everything
.\stop.ps1                     # Stop everything
docker-compose up -d           # Start manually
docker-compose down            # Stop manually
```

### Monitor
```powershell
docker-compose ps              # Check status
docker-compose logs -f         # View all logs
docker stats                   # Resource usage
```

### Restart
```powershell
docker-compose restart         # Restart all
docker-compose restart streamlit   # Restart UI only
```

---

## 🎮 Using the Application

### Step-by-Step Usage
1. **Open**: http://localhost:8501
2. **Select**: Choose video from dropdown
3. **Start**: Click "▶️ Start Stream"
4. **Watch**: Video left, graph right
5. **Stop**: Click "⏹️ Stop Stream"

### What You'll See
- 📹 **Left**: Live video playback
- 📈 **Right**: Real-time fall detection graph
- 📊 **Top**: Metrics (frames, falls, FPS, confidence)
- 🎛️ **Sidebar**: Controls and settings

---

## 🐛 Quick Troubleshooting

### Problem: Containers won't start
```powershell
docker-compose down -v
docker-compose up -d --build
```

### Problem: No videos in dropdown
```powershell
# Add videos to:
data\videos\fall\your_video.mp4
data\videos\no_fall\your_video.mp4
```

### Problem: Graph not updating
```powershell
# Click "Stop Stream" then "Start Stream"
# Or restart:
docker-compose restart inference streamlit
```

### Problem: Blank screen
```powershell
# Wait 2-3 seconds after clicking "Start Stream"
# If still blank, check logs:
docker-compose logs streamlit
docker-compose logs inference
```

---

## 📁 Directory Structure

```
fall_detection_rt/
├── app.py                 # Main UI
├── docker-compose.yml     # Docker config
├── start.ps1             # Quick start
├── stop.ps1              # Quick stop
└── data/
    └── videos/
        ├── fall/         # Fall videos here
        └── no_fall/      # Non-fall videos here
```

---

## 🔌 Ports

- **8501**: Streamlit UI (http://localhost:8501)
- **9092**: Kafka Broker
- **2181**: Zookeeper

---

## 📊 Kafka Topics

- **falld.frames**: Video frames
- **falld.predictions**: Fall predictions

---

## 🆘 Emergency Commands

### Kill Everything
```powershell
docker-compose down -v
```

### Clean Docker
```powershell
docker system prune -a --volumes -f
```

### Check What's Running
```powershell
docker ps
netstat -ano | findstr :8501
netstat -ano | findstr :9092
```

---

## 💡 Tips

1. **First Time**: Wait 30 seconds after `docker-compose up -d`
2. **Videos**: Use short clips (< 1 min) for testing
3. **Switching Videos**: Always stop current stream first
4. **Performance**: Close other Docker containers
5. **Logs**: Use `docker-compose logs -f` to debug

---

## 📚 Full Documentation

- **Complete Guide**: See `STARTUP_GUIDE.md`
- **All Commands**: See `COMMANDS.md`
- **Bug Fixes**: See `IMPROVEMENTS.md`
- **Detailed README**: See `README.md`

---

## ✅ Health Check

```powershell
# 1. Docker running?
docker info

# 2. Services up?
docker-compose ps

# 3. UI accessible?
start http://localhost:8501

# 4. Videos present?
dir data\videos\fall
dir data\videos\no_fall
```

---

## 🎯 Common Tasks

### Add New Video
```powershell
# Copy video to appropriate folder
Copy-Item "C:\path\to\video.mp4" "data\videos\fall\"

# Refresh UI (select different video and back)
```

### Upload for Training
1. Open UI
2. Expand "Upload Video for Retraining"
3. Choose file and label
4. Click "Submit & Retrain"
5. Wait for training to complete

### Change Settings
Edit `config.yaml`:
- **Threshold**: `fall_prob: 0.6` (0-1)
- **Resolution**: `image_size: [112, 112]`
- **Window**: `window_size: 8`

Then restart:
```powershell
docker-compose restart inference
```

---

## 🔗 Quick Links

- **UI**: http://localhost:8501
- **Docker Desktop**: Check container status
- **Project**: c:\code-files\fall_detection_rt

---

**📞 Need Help?**

1. Check logs: `docker-compose logs -f`
2. Read `STARTUP_GUIDE.md`
3. See `TROUBLESHOOTING` section in README.md
4. Verify all checklist items in Health Check

---

**🎉 Happy Fall Detecting!**
