import os
import threading
import time
import subprocess
from collections import deque
from typing import List, Tuple, Optional

import base64
import cv2
import numpy as np
import streamlit as st
import yaml
import plotly.graph_objs as go
from datetime import datetime

from kafka_utils import KafkaClient, FrameMessage, PredictionMessage


st.set_page_config(
    page_title="🔴 Real-Time Fall Detection System", 
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Real-Time Fall Detection using Kafka & Deep Learning"
    }
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .status-box {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .status-active {
        background-color: #d4edda;
        border-color: #28a745;
        color: #155724;
    }
    .status-inactive {
        background-color: #f8d7da;
        border-color: #dc3545;
        color: #721c24;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 0.5rem;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_config():
    with open("config.yaml", "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    bs = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
    if bs:
        cfg.setdefault("kafka", {})
        cfg["kafka"]["bootstrap_servers"] = bs
    return cfg


def list_videos(root: str) -> List[Tuple[str, str]]:
    """List videos from any immediate subfolder under root (not just 'fall'/'no_fall').
    Returns list of tuples: (label_folder_name, full_path)
    """
    items: List[Tuple[str, str]] = []
    if not os.path.isdir(root):
        return items
    for entry in sorted(os.listdir(root)):
        d = os.path.join(root, entry)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if fn.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
                items.append((entry, os.path.join(d, fn)))
    return items


def b64_to_bgr(img_b64: str):
    data = base64.b64decode(img_b64)
    arr = np.frombuffer(data, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return img


class StreamConsumers:
    def __init__(self, kafka_bootstrap: str, frames_topic: str, predictions_topic: str, group_ui: str):
        client = KafkaClient(kafka_bootstrap)
        self.frames = client.make_consumer(frames_topic, group_id=group_ui, auto_offset_reset="latest")
        self.preds = client.make_consumer(predictions_topic, group_id=group_ui, auto_offset_reset="latest")
        self.frames_buf = deque(maxlen=1)
        self.preds_buf = deque(maxlen=2048)
        self._stop = threading.Event()
        self.t_frames = threading.Thread(target=self._run_frames, daemon=True)
        self.t_preds = threading.Thread(target=self._run_preds, daemon=True)
        self._running = False

    def start(self):
        if not self._running:
            self._stop.clear()
            self.t_frames = threading.Thread(target=self._run_frames, daemon=True)
            self.t_preds = threading.Thread(target=self._run_preds, daemon=True)
            self.t_frames.start()
            self.t_preds.start()
            self._running = True

    def stop(self):
        self._stop.set()
        self._running = False
        # Clear buffers
        self.frames_buf.clear()
        self.preds_buf.clear()

    def _run_frames(self):
        while not self._stop.is_set():
            try:
                for msg in self.frames:
                    d = msg.value
                    fm = FrameMessage.from_dict(d)
                    self.frames_buf.append(fm)
                    if self._stop.is_set():
                        break
            except Exception as e:
                time.sleep(0.2)

    def _run_preds(self):
        while not self._stop.is_set():
            try:
                for msg in self.preds:
                    d = msg.value
                    pm = PredictionMessage.from_dict(d)
                    self.preds_buf.append(pm)
                    if self._stop.is_set():
                        break
            except Exception:
                time.sleep(0.2)



# Initialize session state
def init_session_state():
    """Initialize all session state variables"""
    if "worm_x" not in st.session_state:
        st.session_state.worm_x = deque(maxlen=500)
    if "worm_y" not in st.session_state:
        st.session_state.worm_y = deque(maxlen=500)
    if "selected_video_id" not in st.session_state:
        st.session_state.selected_video_id = None
    if "run_threads" not in st.session_state:
        st.session_state.run_threads = None
    if "producer_proc" not in st.session_state:
        st.session_state.producer_proc = None
    if "is_streaming" not in st.session_state:
        st.session_state.is_streaming = False
    if "total_frames" not in st.session_state:
        st.session_state.total_frames = 0
    if "total_falls" not in st.session_state:
        st.session_state.total_falls = 0
    if "last_selected_video" not in st.session_state:
        st.session_state.last_selected_video = None
    if "stream_start_time" not in st.session_state:
        st.session_state.stream_start_time = None
    if "graph_update_counter" not in st.session_state:
        st.session_state.graph_update_counter = 0
    if "last_frame_index" not in st.session_state:
        st.session_state.last_frame_index = -1
    if "no_new_frames_count" not in st.session_state:
        st.session_state.no_new_frames_count = 0


def clear_graph_data():
    """Clear all graph-related data"""
    st.session_state.worm_x.clear()
    st.session_state.worm_y.clear()
    st.session_state.total_frames = 0
    st.session_state.total_falls = 0
    st.session_state.graph_update_counter = 0
    st.session_state.last_frame_index = -1
    st.session_state.no_new_frames_count = 0


def stop_existing_stream():
    """Stop any existing stream and clean up resources"""
    # Stop consumer threads
    if st.session_state.run_threads:
        _, sc = st.session_state.run_threads
        sc.stop()
        time.sleep(0.5)  # Give threads time to stop
        st.session_state.run_threads = None
    
    # Terminate producer process
    if st.session_state.producer_proc and st.session_state.producer_proc.poll() is None:
        try:
            st.session_state.producer_proc.terminate()
            st.session_state.producer_proc.wait(timeout=3)
        except Exception:
            try:
                st.session_state.producer_proc.kill()
            except:
                pass
    st.session_state.producer_proc = None
    st.session_state.is_streaming = False
    st.session_state.selected_video_id = None
    st.session_state.stream_start_time = None


# Initialize
init_session_state()
cfg = get_config()

# ==================== HEADER ====================
st.markdown('<h1 class="main-header">🔴 Real-Time Fall Detection System</h1>', unsafe_allow_html=True)

# ==================== SIDEBAR ====================
st.sidebar.title("🎮 Control Panel")

# Video selection
video_items = list_videos(cfg["paths"]["dataset_videos"])
if not video_items:
    st.sidebar.error("⚠️ No videos found! Please add videos to data/videos/ folder")
    st.stop()

video_labels = [f"[{lbl}] {os.path.basename(p)}" for lbl, p in video_items]
selected = st.sidebar.selectbox("📹 Select Dataset Video", options=video_labels, index=0)

# Check if video selection changed
if selected != st.session_state.last_selected_video and st.session_state.is_streaming:
    st.sidebar.warning("⚠️ Please stop current stream before selecting a new video")

# Stream controls
col1, col2 = st.sidebar.columns(2)
with col1:
    start_stream = st.button("▶️ Start Stream", type="primary", disabled=st.session_state.is_streaming)
with col2:
    stop_stream = st.button("⏹️ Stop Stream", type="secondary", disabled=not st.session_state.is_streaming)

# Status indicator
if st.session_state.is_streaming:
    st.sidebar.markdown('<div class="status-box status-active">🟢 <b>Status:</b> STREAMING</div>', unsafe_allow_html=True)
    if st.session_state.stream_start_time:
        elapsed = time.time() - st.session_state.stream_start_time
        st.sidebar.info(f"⏱️ Duration: {int(elapsed)}s")
else:
    st.sidebar.markdown('<div class="status-box status-inactive">🔴 <b>Status:</b> STOPPED</div>', unsafe_allow_html=True)

st.sidebar.markdown("---")

# Upload and retrain section
with st.sidebar.expander("📤 Upload Video for Retraining"):
    up_file = st.file_uploader("Upload video", type=["mp4", "avi", "mov", "mkv"])
    label = st.selectbox("Video Label", options=["fall", "no_fall"], index=1)
    submit = st.button("Submit & Retrain", type="primary")

st.sidebar.markdown("---")
st.sidebar.info("💡 **Tip:** Start stream to see real-time fall detection with video playback and prediction graph")

# ==================== MAIN LAYOUT ====================
# Metrics row
metric_cols = st.columns(4)
with metric_cols[0]:
    st.metric("📊 Total Frames", st.session_state.total_frames)
with metric_cols[1]:
    st.metric("⚠️ Falls Detected", st.session_state.total_falls)
with metric_cols[2]:
    if st.session_state.is_streaming and st.session_state.stream_start_time:
        fps = st.session_state.total_frames / max((time.time() - st.session_state.stream_start_time), 1)
        st.metric("🎥 FPS", f"{fps:.1f}")
    else:
        st.metric("🎥 FPS", "0.0")
with metric_cols[3]:
    if st.session_state.worm_y:
        avg_conf = sum(st.session_state.worm_y) / len(st.session_state.worm_y)
        st.metric("🎯 Avg Confidence", f"{avg_conf:.2%}")
    else:
        st.metric("🎯 Avg Confidence", "0%")

st.markdown("---")

# Main content area
col_video, col_graph = st.columns([1, 1])

with col_video:
    st.markdown("### 📹 Video Stream")
    video_placeholder = st.empty()
    info_placeholder = st.empty()

with col_graph:
    st.markdown("### 📈 Real-Time Fall Detection Graph")
    chart_placeholder = st.empty()

# ==================== STREAM HANDLERS ====================
if start_stream and selected:
    # Clear previous data when starting new stream
    clear_graph_data()
    stop_existing_stream()
    
    sel_idx = video_labels.index(selected)
    sel_label, sel_path = video_items[sel_idx]
    video_id = os.path.splitext(os.path.basename(sel_path))[0]
    
    st.session_state.selected_video_id = video_id
    st.session_state.last_selected_video = selected
    st.session_state.stream_start_time = time.time()
    
    # Start producer process
    abs_path = os.path.abspath(sel_path)
    st.session_state.producer_proc = subprocess.Popen(
        ["python", "stream_video.py", "--video", abs_path, "--video_id", video_id],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Give producer time to start
    time.sleep(1)
    
    # Start consumers
    sc = StreamConsumers(
        kafka_bootstrap=cfg["kafka"]["bootstrap_servers"],
        frames_topic=cfg["kafka"]["frames_topic"],
        predictions_topic=cfg["kafka"]["predictions_topic"],
        group_ui=cfg["kafka"]["group_ui"],
    )
    sc.start()
    st.session_state.run_threads = (None, sc)
    st.session_state.is_streaming = True
    
    st.success(f"✅ Started streaming: {os.path.basename(sel_path)}")
    time.sleep(0.5)
    st.rerun()

if stop_stream:
    stop_existing_stream()
    clear_graph_data()
    st.success("✅ Stream stopped successfully")
    time.sleep(0.5)
    st.rerun()

# ==================== LIVE RENDERING LOOP ====================
if st.session_state.is_streaming and st.session_state.run_threads:
    _, sc = st.session_state.run_threads
    vid_filter = st.session_state.selected_video_id
    
    # Track if we updated anything this iteration
    frame_updated = False
    graph_updated = False
    current_frame_index = st.session_state.last_frame_index
    
    # Process frames and predictions for smooth real-time display
    for iteration in range(100):  # More iterations for smoother playback
        # Display latest frame EVERY iteration for smooth video
        if sc.frames_buf:
            fm = sc.frames_buf[-1]
            if not vid_filter or fm.video_id == vid_filter:
                frame = b64_to_bgr(fm.image_b64)
                if frame is not None:
                    # Convert BGR->RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    video_placeholder.image(frame_rgb, channels="RGB", use_column_width=True)
                    info_placeholder.info(f"📹 **Video:** `{fm.video_id}` | **Frame:** `{fm.frame_index}`")
                    st.session_state.total_frames = fm.frame_index + 1
                    frame_updated = True
                    
                    # Track if we're getting new frames
                    if fm.frame_index > current_frame_index:
                        current_frame_index = fm.frame_index
                        st.session_state.last_frame_index = current_frame_index
                        st.session_state.no_new_frames_count = 0  # Reset counter
                    else:
                        st.session_state.no_new_frames_count += 1
        
        # Process predictions ONE AT A TIME for smooth animation
        if sc.preds_buf:
            threshold = float(cfg["model"].get("thresholds", {}).get("fall_prob", 0.6))
            
            # Only process ONE new prediction per iteration for smooth real-time effect
            for pm in list(sc.preds_buf):
                if vid_filter and pm.video_id != vid_filter:
                    continue
                    
                # Check if this prediction is new (not already in our graph)
                if not st.session_state.worm_x or pm.frame_index > max(st.session_state.worm_x):
                    st.session_state.worm_x.append(pm.frame_index)
                    st.session_state.worm_y.append(pm.prob_fall)
                    
                    # Count falls
                    if pm.prob_fall >= threshold:
                        st.session_state.total_falls += 1
                    
                    graph_updated = True
                    # Break after adding ONE prediction for smooth display
                    break
        
        # Update graph ONLY when we have new data (inside the loop for real-time updates)
        if st.session_state.worm_x and st.session_state.worm_y and graph_updated:
            x = list(st.session_state.worm_x)
            y = list(st.session_state.worm_y)
            
            fig = go.Figure()
            
            # Main line
            fig.add_trace(go.Scatter(
                x=x, 
                y=y, 
                mode="lines",
                line=dict(color="#1f77b4", width=2),
                name="Fall Probability",
                fill='tozeroy',
                fillcolor='rgba(31, 119, 180, 0.2)'
            ))
            
            # Fall threshold line
            thr = float(cfg["model"].get("thresholds", {}).get("fall_prob", 0.6))
            fig.add_hline(
                y=thr, 
                line_dash="dash", 
                line_color="orange",
                annotation_text=f"Threshold ({thr})",
                annotation_position="right"
            )
            
            # Mark spikes where prob >= threshold
            spikes_x = [xi for xi, yi in zip(x, y) if yi >= thr]
            spikes_y = [yi for yi in y if yi >= thr]
            if spikes_x:
                fig.add_trace(go.Scatter(
                    x=spikes_x, 
                    y=spikes_y, 
                    mode="markers",
                    marker=dict(color="red", size=10, symbol="triangle-up"),
                    name="Fall Detected"
                ))
            
            fig.update_layout(
                margin=dict(l=40, r=40, t=40, b=40),
                yaxis=dict(range=[0, 1], title="Fall Probability"),
                xaxis=dict(title="Frame Index"),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                hovermode='x unified',
                plot_bgcolor='rgba(240, 240, 240, 0.5)',
                paper_bgcolor='white',
            )
            
            # Increment counter for unique key
            st.session_state.graph_update_counter += 1
            
            chart_placeholder.plotly_chart(
                fig,
                use_container_width=True,
                key=f"graph-{st.session_state.selected_video_id}-{st.session_state.graph_update_counter}"
            )
            
            graph_updated = False  # Reset flag after update
        
        # Faster sleep for smoother video playback
        time.sleep(0.03)  # 30ms = ~33 FPS display rate
    
    # Check if video has finished (no new frames for a while)
    if st.session_state.no_new_frames_count > 200:  # ~6 seconds of no new frames
        # Video is complete - show final message and KEEP the graph
        if sc.frames_buf:
            info_placeholder.success(f"✅ Video processing complete! Total frames: {st.session_state.total_frames}")
        st.info("🎬 **Video finished!** The graph shows complete results. Click 'Stop Stream' to select another video.")
        
        # Don't rerun - this keeps the graph displayed
        # User must click "Stop Stream" to continue
    else:
        # Continue streaming - rerun to update
        st.rerun()

elif not st.session_state.is_streaming:
    # Show placeholder when not streaming
    with col_video:
        video_placeholder.info("⏸️ No active stream. Select a video and click 'Start Stream' to begin.")
    with col_graph:
        chart_placeholder.info("📊 Graph will appear here when streaming starts.")

# ==================== UPLOAD AND RETRAIN ====================
if submit and up_file is not None:
    user_dir = os.path.join(cfg["paths"]["user_videos"], label)
    os.makedirs(user_dir, exist_ok=True)
    out_path = os.path.join(user_dir, up_file.name)
    
    with st.spinner(f"💾 Saving {up_file.name}..."):
        with open(out_path, "wb") as f:
            f.write(up_file.getbuffer())
    
    st.success(f"✅ Saved {out_path}")
    
    with st.spinner("🔄 Starting background fine-tuning... This may take a few minutes."):
        weights_out = cfg["model"]["weights_path"]
        data_root = cfg["paths"]["dataset_videos"]
        
        cmd = (
            f'python -m models.train '
            f'--data_root "{data_root}" '
            f'--weights_out "{weights_out}" '
            f'--epochs {cfg["training"]["epochs"]} '
            f'--batch_size {cfg["training"]["batch_size"]} '
            f'--lr {cfg["training"]["lr"]} '
            f'--num_workers {cfg["training"]["num_workers"]} '
            f'--image_w {cfg["model"]["image_size"][0]} '
            f'--image_h {cfg["model"]["image_size"][1]} '
            f'--seq_len {cfg["model"]["window_size"]}'
        )
        
        result = os.system(cmd)
        
        if result == 0:
            st.success("✅ Training finished! Inference service will auto-reload weights within a few seconds.")
        else:
            st.error("❌ Training failed. Please check the console for errors.")

