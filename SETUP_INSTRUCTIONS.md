# 🎥 Sports Tracking Project - Complete Setup Guide

**Multi-Object Detection & Persistent ID Tracking in Sports/Event Videos**

---

## 📦 What You Have

A **complete, production-ready** computer vision pipeline with:

- ✅ **YOLOv5 Object Detection** - Multi-scale, real-time detection
- ✅ **Kalman Filter Tracking** - Motion prediction & smoothing
- ✅ **Hungarian Algorithm** - Optimal object-detection matching
- ✅ **Persistent ID Assignment** - Consistent tracking across frames
- ✅ **Occlusion Handling** - Motion history for re-entry
- ✅ **Web Dashboard** - Beautiful Streamlit visualization
- ✅ **CLI Tool** - Command-line processing
- ✅ **Complete Documentation** - Setup guides, examples, troubleshooting

---

## 📁 File List & Purpose

### Core Files (Must Have)

| File | Purpose |
|------|---------|
| **main.py** | Main detection + tracking pipeline (350+ lines) |
| **tracking.py** | Kalman filter & Hungarian algorithm (450+ lines) |
| **utils.py** | Video I/O, visualization, utilities (350+ lines) |
| **config.py** | Configuration management (100+ lines) |
| **app.py** | Streamlit web dashboard (450+ lines) |
| **requirements.txt** | Python dependencies (18 packages) |

### Documentation

| File | Purpose |
|------|---------|
| **README.md** | Full documentation, features, configuration |
| **QUICKSTART_VS_CODE.md** | Quick start specifically for VS Code |
| **SETUP_INSTRUCTIONS.md** | This file - step-by-step setup |

### Utilities

| File | Purpose |
|------|---------|
| **example_usage.py** | 7 usage examples (500+ lines) |
| **test_installation.py** | Verify all dependencies installed |
| **setup_and_run.sh** | Automated setup (Linux/macOS) |
| **setup_and_run.bat** | Automated setup (Windows) |

---

## 🚀 FASTEST WAY TO RUN (5 Minutes)

### 1️⃣ Download All Files

Download **all 12 files** from outputs folder to one directory.

```
your-project-folder/
├── main.py
├── tracking.py
├── utils.py
├── config.py
├── app.py
├── requirements.txt
├── test_installation.py
├── setup_and_run.sh
├── setup_and_run.bat
└── (other files)
```

### 2️⃣ Open in VS Code

```
File → Open Folder → Select your-project-folder
```

### 3️⃣ Run Setup (Choose One)

**On Windows:**
```bash
setup_and_run.bat
```

**On macOS/Linux:**
```bash
chmod +x setup_and_run.sh
./setup_and_run.sh
```

**Or Manual:**
```bash
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
mkdir -p sample_videos outputs logs
```

### 4️⃣ Add Your Video

Place a sports/event video at:
```
sample_videos/input.mp4
```

Or download one:
```bash
pip install yt-dlp
yt-dlp -f "best[height<=720]" "https://youtube.com/watch?v=VIDEO_ID" -o "sample_videos/input.mp4"
```

### 5️⃣ Run Dashboard

```bash
streamlit run app.py
```

**Dashboard opens automatically** → Configure settings → Click "Run Detection & Tracking" → View results!

---

## 🎯 Three Ways to Use

### Method 1: Web Dashboard (Easiest) ⭐

```bash
streamlit run app.py
```

**Best for:**
- Beginners
- Visual configuration
- Quick testing
- Monitoring progress

**Features:**
- Sidebar configuration
- Real-time progress
- 4 tabs: Processing, Results, Statistics, Info
- Video preview
- JSON results explorer

---

### Method 2: Command Line (Fastest)

```bash
# Basic
python3 main.py

# With options
python3 main.py \
    --input sample_videos/input.mp4 \
    --output outputs/tracked.mp4 \
    --model yolov5m \
    --device cpu \
    --conf-thresh 0.5 \
    --max-frames 500
```

**Best for:**
- Automation
- Batch processing
- Scripts
- CI/CD pipelines

---

### Method 3: Python API (Most Control)

```python
from main import SportTrackingPipeline
from config import VIDEO_CONFIG, DETECTION_CONFIG, TRACKING_CONFIG

# Customize
DETECTION_CONFIG['model'] = 'yolov5l'
DETECTION_CONFIG['device'] = 'cuda'
TRACKING_CONFIG['max_age'] = 50

# Run
pipeline = SportTrackingPipeline()
output = pipeline.process_video('input.mp4', 'output.mp4')
```

**Best for:**
- Custom workflows
- Integration
- Advanced processing

---

## ⚙️ Configuration Guide

Edit `config.py` to customize behavior:

### Detection Settings

```python
DETECTION_CONFIG = {
    'model': 'yolov5m',        # Model size: n, s, m, l, x
    'device': 'cpu',            # 'cpu' or 'cuda'
    'conf_threshold': 0.5,      # 0.0-1.0, lower = more detections
    'iou_threshold': 0.45,      # NMS overlap threshold
}
```

**Model Comparison:**
- `yolov5n` = Fastest, least accurate (CPU)
- `yolov5s` = Balanced (CPU)
- `yolov5m` = **RECOMMENDED**
- `yolov5l` = High accuracy (GPU)
- `yolov5x` = Maximum accuracy (GPU)

### Tracking Settings

```python
TRACKING_CONFIG = {
    'max_age': 30,              # Frames to keep track without detection
    'min_hits': 3,              # Detections before assigning permanent ID
    'iou_threshold': 0.3,       # IoU threshold for matching
    'max_distance': 50,         # Max pixel distance for centroid matching
    'use_kalman': True,         # Motion prediction
}
```

**Tuning Guide:**
- High `max_age` → Tolerates longer occlusions
- Low `min_hits` → Faster ID assignment
- Adjust `max_distance` for your video resolution

### Video Settings

```python
VIDEO_CONFIG = {
    'input_path': 'sample_videos/input.mp4',
    'output_path': 'outputs/tracked_output.mp4',
    'max_frames': None,         # None = all frames
    'sample_rate': 1,           # Process every nth frame
    'confidence_threshold': 0.5,
}
```

---

## 🎬 Video Requirements

### Minimum Requirements
- Duration: 15 seconds+
- Resolution: 480p+
- Multiple moving objects
- Reasonably good lighting

### Recommended
- Sports/Event videos
- 30-300 seconds duration
- 720p+ resolution
- Consistent lighting

### Supported Sources
- YouTube (public videos)
- Your local files
- Downloaded sports clips
- Crowd/public event footage

### NOT Suitable
- Very dark videos
- Extremely blurry footage
- Single object only
- Very crowded scenes (1000+ objects)

---

## 📊 Understanding Output

### Output Files

```
outputs/
├── tracked_output.mp4              ← Main result video
└── tracked_output_results.json     ← Detailed statistics
```

### Video Annotations
- **Colored Boxes** = Detected objects
- **ID Numbers** = Persistent track IDs
- **Motion Trails** = Historical path
- **Confidence** = Detection score
- **Frame Counter** = Current frame

### JSON Results Include

```json
{
  "metadata": {
    "fps": 30.0,
    "frame_count": 900,
    "width": 1280,
    "height": 720
  },
  "frames": [
    {
      "frame_idx": 0,
      "detections": 5,
      "active_tracks": 3,
      "tracks": [
        {
          "track_id": 1,
          "bbox": [100, 150, 200, 300],
          "centroid": [150, 225],
          "confidence": 0.95,
          "hits": 15,
          "age": 15
        }
      ]
    }
  ]
}
```

### Dashboard Graphs
- Detection count per frame
- Active tracks over time
- Track duration distribution
- Confidence score distribution

---

## 🔧 Troubleshooting

### Problem: "ModuleNotFoundError"

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall
pip install -r requirements.txt
```

### Problem: Slow Processing

**Reduce model size:**
```bash
python3 main.py --model yolov5n
```

**Or reduce frames:**
Edit `config.py`:
```python
VIDEO_CONFIG['max_frames'] = 300  # Process only 300 frames
```

### Problem: Out of Memory

```bash
# Use smaller model
python3 main.py --model yolov5n --device cpu
```

### Problem: Poor Tracking Quality

Edit `config.py`:
```python
TRACKING_CONFIG['min_hits'] = 2        # Faster ID assignment
TRACKING_CONFIG['max_age'] = 50        # Keep tracks longer
DETECTION_CONFIG['conf_threshold'] = 0.4  # Lower threshold
```

### Problem: CUDA/GPU Errors

```bash
# Use CPU instead
python3 main.py --device cpu

# Or reinstall PyTorch
pip uninstall torch torchvision -y
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

---

## ✅ Verification

### Test Installation

```bash
python3 test_installation.py
```

Should show:
- ✓ Python version
- ✓ All packages installed
- ✓ Project files present
- ✓ Directories created
- ✓ YOLOv5 model loads

### Test with 100 Frames

Edit `config.py`:
```python
VIDEO_CONFIG['max_frames'] = 100
```

Run:
```bash
python3 main.py
```

Should complete in < 1 minute.

---

## 📈 Performance Tips

### Faster Processing
1. Use smaller model: `yolov5n`
2. Reduce resolution: Edit `config.py` IMGSZ
3. Skip frames: Set `sample_rate: 2`
4. Limit frames: Set `max_frames: 500`
5. Use GPU: Ensure CUDA installed

### Better Accuracy
1. Use larger model: `yolov5l`
2. Lower confidence threshold
3. Increase `max_age` for patience
4. Use GPU acceleration

### Balanced (Recommended)
1. Model: `yolov5m`
2. Device: CPU (or GPU if available)
3. Confidence: 0.5
4. All frames, no skipping

---

## 🎯 Complete Workflow

```bash
# 1. Setup (once)
chmod +x setup_and_run.sh
./setup_and_run.sh

# 2. Add video
# Place at: sample_videos/input.mp4

# 3. Verify installation
python3 test_installation.py

# 4. Run processing
streamlit run app.py
# OR
python3 main.py

# 5. Check results
# Video: outputs/tracked_output.mp4
# Stats: outputs/tracked_output_results.json

# 6. View in dashboard
# Open browser: http://localhost:8501
```

---

## 📚 Files Deep Dive

### main.py (Core Pipeline)
- Loads YOLOv5 model
- Processes video frame-by-frame
- Integrates detection + tracking
- Handles visualization
- Saves results

### tracking.py (Smart Tracking)
- **Kalman Filter**: Predicts object motion
- **Hungarian Algorithm**: Optimal matching
- **Track Class**: Stores object history
- **Tracker Class**: Manages all tracks

### utils.py (Utilities)
- VideoProcessor: Read video
- VideoWriter: Write output
- Visualizer: Draw annotations
- Helper functions

### config.py (Settings)
- All parameters in one place
- Easy to modify
- Well-commented

### app.py (Web Dashboard)
- Streamlit interface
- 4 analysis tabs
- Real-time graphs
- Results visualization

---

## 🎓 For Assignment Submission

Include:
1. **All 12 code files** (this package)
2. **Input video** (public source with link)
3. **Output video** (tracked_output.mp4)
4. **Results JSON** (tracked_output_results.json)
5. **README.md** (documentation)

---

## 📞 Quick Help

| Question | Answer |
|----------|--------|
| How to run? | `streamlit run app.py` |
| How to configure? | Edit `config.py` |
| Where's the output? | `outputs/tracked_output.mp4` |
| How to verify setup? | `python3 test_installation.py` |
| Why is it slow? | Use smaller model or GPU |
| How to use CLI? | `python3 main.py --help` |
| How to customize? | Edit `config.py` or use CLI args |
| Where's documentation? | `README.md` or `QUICKSTART_VS_CODE.md` |

---

## 🎉 You're Ready!

1. Download all files
2. Run setup script
3. Add your video
4. Run: `streamlit run app.py`
5. Configure & process
6. View results!

**Estimated time: 5-10 minutes setup + processing time**

---

**Questions? See:**
- `README.md` - Full documentation
- `QUICKSTART_VS_CODE.md` - VS Code specific guide
- `example_usage.py` - Code examples
- `test_installation.py` - Verify installation

**Ready to go! 🚀**
