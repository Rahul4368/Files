# 🚀 Quick Start Guide - VS Code

Complete step-by-step guide to run the Sports Tracking project in Visual Studio Code.

---

## 📋 Prerequisites

- Visual Studio Code installed
- Python 3.8+ installed
- Git (optional, for cloning)

---

## ⚡ 5-Minute Setup

### Step 1: Open Project in VS Code

```
File → Open Folder → Select sports-tracking-project
```

### Step 2: Open Terminal

```
Ctrl + ` (backtick) or View → Terminal
```

### Step 3: Run Setup Script

**Windows:**
```bash
setup_and_run.bat
```

**macOS/Linux:**
```bash
chmod +x setup_and_run.sh
./setup_and_run.sh
```

✅ Script will:
- Create Python virtual environment
- Install all dependencies
- Create necessary directories

---

## 📹 Add Your Video

### Option A: Add Local Video

1. Create folder: `sports-tracking-project/sample_videos/`
2. Add your video as: `sample_videos/input.mp4`

### Option B: Download from YouTube

In terminal (with venv activated):

```bash
pip install yt-dlp

yt-dlp -f "best[height<=720]" "https://youtube.com/watch?v=VIDEO_ID" \
    -o "sample_videos/input.mp4"
```

Recommended public sports videos:
- Cricket highlights
- Football match clips
- Basketball games
- Marathon races
- Crowd footage

---

## 🎮 Running the Project

### Option 1: Web Dashboard (Easiest)

Terminal:
```bash
streamlit run app.py
```

Your browser will open automatically showing the dashboard.

**In Dashboard:**
1. Configure settings in left sidebar
2. Set input video path
3. Click "▶️ Run Detection & Tracking"
4. View results in tabs

### Option 2: Command Line

Terminal:
```bash
python3 main.py --input sample_videos/input.mp4 --output outputs/tracked.mp4
```

With options:
```bash
python3 main.py \
    --input sample_videos/input.mp4 \
    --output outputs/tracked.mp4 \
    --model yolov5m \
    --device cpu \
    --conf-thresh 0.5
```

### Option 3: Python Script

1. Open `example_usage.py`
2. Edit example number (1-7)
3. Run in terminal:
```bash
python example_usage.py 1
```

---

## 📁 Project Structure in VS Code

```
sports-tracking-project/
├── main.py                 ← Core pipeline
├── app.py                  ← Web dashboard
├── tracking.py             ← Tracking algorithm
├── config.py               ← Configuration
├── utils.py                ← Helper functions
├── requirements.txt        ← Dependencies
├── sample_videos/          ← Your input videos
│   └── input.mp4          (add your video here)
├── outputs/                ← Results
│   ├── tracked_output.mp4
│   └── tracked_output_results.json
└── README.md               ← Full documentation
```

---

## ⚙️ Configuration in VS Code

Edit `config.py` to customize:

```python
# Video settings
VIDEO_CONFIG = {
    'input_path': 'sample_videos/input.mp4',
    'max_frames': None,  # None = all frames
    'confidence_threshold': 0.5,
}

# Detection model
DETECTION_CONFIG = {
    'model': 'yolov5m',  # n, s, m, l, x
    'device': 'cpu',     # 'cpu' or 'cuda'
    'conf_threshold': 0.5,
}

# Tracking settings
TRACKING_CONFIG = {
    'max_age': 30,       # Frames without detection
    'min_hits': 3,       # Min detections for ID
    'use_kalman': True,  # Motion prediction
}
```

### Model Options

| Model | Speed | Accuracy | Best For |
|-------|-------|----------|----------|
| yolov5n | ⚡⚡⚡ Fast | Low | Quick tests, CPU |
| yolov5s | ⚡⚡ | Medium | CPU/GPU |
| yolov5m | ⚡ | High | **Recommended** |
| yolov5l | Slow | Very High | GPU, accuracy |
| yolov5x | Very Slow | Maximum | GPU, maximum |

---

## 🐛 Troubleshooting in VS Code

### Issue: "No module named 'torch'"

Terminal:
```bash
# Ensure venv is activated
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

pip install torch torchvision
```

### Issue: "Python interpreter not found"

VS Code:
1. `Ctrl + Shift + P`
2. Type: "Python: Select Interpreter"
3. Choose: `./venv/bin/python`

### Issue: "Module 'yolov5' not found"

Terminal:
```bash
pip install yolov5
```

### Issue: "Port 8501 already in use" (Streamlit)

Terminal:
```bash
streamlit run app.py --server.port 8502
```

### Issue: Slow Processing

Edit `config.py`:
```python
DETECTION_CONFIG['model'] = 'yolov5n'  # Use smaller model
VIDEO_CONFIG['sample_rate'] = 2  # Process every 2nd frame
```

---

## 📊 Viewing Results

### Output Files Location

```
outputs/
├── tracked_output.mp4          ← Video with tracking
└── tracked_output_results.json ← Detailed results
```

### How to View

**Video:**
- Double-click `tracked_output.mp4`
- Shows boxes, IDs, trails

**Statistics:**
- Open Streamlit dashboard
- Go to "Results Analysis" tab

**JSON Data:**
- Open in text editor to inspect raw data

---

## 🎯 Example Workflow

### Complete Step-by-Step

```
1. Open VS Code
   File → Open Folder → sports-tracking-project

2. Open Terminal
   Ctrl + `

3. Run setup
   ./setup_and_run.sh  # or setup_and_run.bat on Windows

4. Add your video
   Place in: sample_videos/input.mp4

5. Run dashboard
   streamlit run app.py

6. Configure & Process
   - Adjust settings in sidebar
   - Click "Run Detection & Tracking"
   - Wait for processing

7. View Results
   - Check "Results Analysis" tab
   - View video: outputs/tracked_output.mp4
   - View stats: outputs/tracked_output_results.json
```

---

## 🎬 Testing with Sample Videos

### Quick Test (Small Video)

```bash
# Create test: just 100 frames
# Edit config.py:
VIDEO_CONFIG['max_frames'] = 100

# Run
python3 main.py
```

### Full Processing

```bash
# Edit config.py:
VIDEO_CONFIG['max_frames'] = None  # All frames

# Run
python3 main.py
```

---

## 📈 Understanding Output

### Tracked Video Shows:
- 🟥 **Red Box** = Object detection
- **ID:** = Unique persistent identifier
- **Trail** = Historical path of object
- **Frame #** = Current frame number

### JSON Results Include:
- Track IDs (persistent across frames)
- Bounding boxes per frame
- Confidence scores
- Motion trails
- Statistics

### Dashboard Shows:
- Graphs of detections over time
- Active tracks timeline
- Track statistics (duration, confidence)

---

## 🚀 Advanced Options

### GPU Acceleration (NVIDIA)

1. Install CUDA: https://developer.nvidia.com/cuda-downloads
2. Edit `config.py`:
   ```python
   DETECTION_CONFIG['device'] = 'cuda'
   ```
3. Run - should be 3-5x faster!

### Custom Video Processing

Edit `main.py` or use Python API in `example_usage.py`:

```python
from main import SportTrackingPipeline

pipeline = SportTrackingPipeline()
output = pipeline.process_video('your_video.mp4', 'output.mp4')
```

### Batch Process Multiple Videos

Edit `example_usage.py` Example 5:

```python
videos = ['video1.mp4', 'video2.mp4', 'video3.mp4']
# Run
python example_usage.py 5
```

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Setup | `./setup_and_run.sh` |
| Web Dashboard | `streamlit run app.py` |
| CLI Processing | `python main.py --input video.mp4` |
| Show Config | `python example_usage.py 7` |
| Help | `python main.py --help` |

---

## ✅ Checklist for Assignment

- ✅ Multi-object detection (YOLOv5)
- ✅ Persistent ID tracking
- ✅ Handles occlusion
- ✅ Handles motion blur
- ✅ Handles scale changes
- ✅ Handles camera motion
- ✅ Public video source
- ✅ Source link recorded
- ✅ Complete documentation
- ✅ Runs in VS Code

---

## 📚 Full Documentation

See `README.md` for:
- Complete feature list
- Detailed configuration
- Troubleshooting guide
- Performance tips
- Technology details

---

**🎉 You're Ready! Start with `streamlit run app.py`**

For any issues, check README.md or run examples.
