# 🎥 Multi-Object Detection & Persistent ID Tracking in Sports Videos

Complete computer vision pipeline for detecting and tracking multiple moving objects in public sports/event footage with persistent ID assignment.

## 📋 Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Usage](#usage)
- [Configuration](#configuration)
- [Video Sources](#video-sources)
- [Output](#output)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### Detection
- **YOLOv5** object detection with multiple model sizes
- Real-time multi-scale object detection
- Configurable confidence thresholds

### Tracking
- **Hungarian Algorithm** for optimal object-detection assignment
- **Kalman Filter** for motion prediction
- **Centroid-based** distance matching
- **IoU-based** bounding box overlap matching

### Robustness
- ✅ Handles occlusion between objects
- ✅ Manages motion blur and scale changes
- ✅ Supports partial visibility and re-entry
- ✅ Differentiates similar-looking objects with motion history
- ✅ Camera motion compensation

### Output
- Tracked video with bounding boxes and IDs
- Motion trails for each object
- JSON results with detailed statistics
- Web-based visualization dashboard

---

## 🛠️ Requirements

```
Python 3.8+
pip (Python package manager)
4GB+ RAM (8GB+ recommended)
GPU optional (CUDA for faster inference)
```

---

## 🚀 Quick Start

### Option 1: Automatic Setup (Recommended)

```bash
# Clone/Download project
cd sports-tracking-project

# Run setup script
chmod +x setup_and_run.sh
./setup_and_run.sh
```

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p sample_videos outputs logs
```

---

## 📁 Project Structure

```
sports-tracking-project/
├── main.py                    # Core detection + tracking pipeline
├── tracking.py               # Kalman filter & Hungarian algorithm
├── utils.py                  # Video I/O & visualization utilities
├── config.py                 # Configuration parameters
├── app.py                    # Streamlit web dashboard
├── requirements.txt          # Python dependencies
├── setup_and_run.sh         # Automated setup script
├── README.md                # This file
├── sample_videos/           # Input video directory
├── outputs/                 # Output directory
└── logs/                    # Log directory
```

---

## 💻 Usage

### Method 1: Web Dashboard (Recommended)

```bash
# Activate virtual environment
source venv/bin/activate

# Run Streamlit app
streamlit run app.py
```

Then:
1. Configure detection/tracking settings in sidebar
2. Input video path
3. Click "▶️ Run Detection & Tracking"
4. View results in different tabs

### Method 2: Command Line Interface

```bash
# Basic usage
python3 main.py --input sample_videos/input.mp4 --output outputs/tracked.mp4

# With custom settings
python3 main.py \
    --input sample_videos/input.mp4 \
    --output outputs/tracked.mp4 \
    --model yolov5m \
    --device cuda \
    --conf-thresh 0.5 \
    --max-frames 500
```

### Method 3: Python API

```python
from main import SportTrackingPipeline
from config import VIDEO_CONFIG, DETECTION_CONFIG, TRACKING_CONFIG

# Update configs
VIDEO_CONFIG['input_path'] = 'sample_videos/input.mp4'
DETECTION_CONFIG['model'] = 'yolov5m'
DETECTION_CONFIG['device'] = 'cuda'  # or 'cpu'
TRACKING_CONFIG['max_age'] = 30

# Run pipeline
pipeline = SportTrackingPipeline()
output = pipeline.process_video()
print(f"Output: {output}")
```

---

## ⚙️ Configuration

Edit `config.py` to customize settings:

### Video Configuration
```python
VIDEO_CONFIG = {
    'input_path': 'sample_videos/input.mp4',
    'output_path': 'outputs/tracked_output.mp4',
    'sample_rate': 1,           # Process every nth frame
    'max_frames': None,         # None = all frames
    'confidence_threshold': 0.5,
}
```

### Detection Configuration
```python
DETECTION_CONFIG = {
    'model': 'yolov5m',         # n, s, m, l, x
    'device': 'cpu',            # 'cuda' or 'cpu'
    'conf_threshold': 0.5,      # Detection confidence
    'iou_threshold': 0.45,      # NMS IoU threshold
}
```

### Tracking Configuration
```python
TRACKING_CONFIG = {
    'max_age': 30,              # Frames without detection
    'min_hits': 3,              # Min detections for ID
    'iou_threshold': 0.3,       # Matching threshold
    'max_distance': 50,         # Max pixel distance
    'use_kalman': True,         # Motion prediction
}
```

### Model Sizes
| Size | Accuracy | Speed | Parameters |
|------|----------|-------|-----------|
| nano (n) | Low | ⚡⚡⚡ | 1.9M |
| small (s) | Medium | ⚡⚡ | 7.2M |
| medium (m) | High | ⚡ | 20.9M |
| large (l) | Very High | Medium | 47.2M |
| xlarge (x) | Maximum | Slow | 86.7M |

---

## 🎬 Video Sources

### Recommended Free Sources

**Sports Videos:**
- YouTube (public sports footage, matches, races)
- Kaggle Sports Datasets
- GitHub computer vision repositories

**How to Download:**

```bash
# Using youtube-dl (already in requirements.txt)
pip install yt-dlp

# Download video
yt-dlp -f "best[height<=720]" "https://youtube.com/watch?v=VIDEO_ID" -o "sample_videos/input.mp4"
```

**Suitable Video Types:**
- ✅ Cricket matches
- ✅ Football/Soccer games
- ✅ Basketball games
- ✅ Volleyball matches
- ✅ Tennis matches
- ✅ Marathon/Race events
- ✅ Crowd footage
- ✅ Traffic scenes
- ✅ Drone footage

**Video Requirements:**
- Duration: 30 seconds to 10 minutes recommended
- Resolution: 480p to 1080p
- Multiple moving objects
- Reasonably good lighting

---

## 📊 Output

### Output Files

```
outputs/
├── tracked_output.mp4          # Video with tracking annotations
└── tracked_output_results.json # Detailed tracking results
```

### Video Annotations
- **Bounding Boxes**: Color-coded by track ID
- **Track IDs**: Persistent unique identifiers
- **Motion Trails**: Historical path of each object
- **Confidence Scores**: Detection confidence
- **Frame Counter**: Current frame number

### JSON Results Structure
```json
{
  "metadata": {
    "source_video": "sample_videos/input.mp4",
    "fps": 30.0,
    "frame_count": 900,
    "width": 1280,
    "height": 720,
    "detection_model": "yolov5m",
    "tracking_config": {...},
    "timestamp": "2024-04-06T12:30:45.123456"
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
          "age": 15,
          "trail": [[150, 225], [151, 224], ...]
        }
      ]
    }
  ]
}
```

---

## 📈 Understanding Results

### Key Metrics

- **Track ID**: Unique persistent identifier for each object
- **Frames Seen**: How many frames this object was detected
- **Avg Confidence**: Average detection confidence
- **Duration**: Time the object was tracked (frames / fps)

### Visualization Dashboard

The Streamlit dashboard provides:
1. **Processing Tab**: Run detection, view input info
2. **Results Tab**: Frame-by-frame analysis, detection trends
3. **Statistics Tab**: Track duration, confidence distributions
4. **Information Tab**: System details and documentation

---

## 🐛 Troubleshooting

### Issue: "torch not found" or CUDA errors

```bash
# Reinstall PyTorch CPU version
pip uninstall torch torchvision -y
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Or for GPU (CUDA 12.1)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### Issue: Out of memory (OOM)

```bash
# Use smaller YOLOv5 model
python3 main.py --model yolov5n  # nano
# or
python3 main.py --model yolov5s  # small
```

### Issue: Video codec errors

```bash
# Ensure ffmpeg is installed
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

### Issue: Slow processing

1. Use smaller model: `--model yolov5n`
2. Use GPU: `--device cuda`
3. Reduce resolution: Edit `config.py` IMGSZ
4. Process fewer frames: `--max-frames 500`

### Issue: Poor tracking quality

1. Increase `min_hits` (more detections before ID)
2. Decrease `max_age` (remove old tracks faster)
3. Adjust `max_distance` for your video resolution
4. Try larger model: `--model yolov5l`

---

## 📝 Example Workflow

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Download video (if needed)
yt-dlp -f "best[height<=720]" "YOUR_VIDEO_URL" -o "sample_videos/input.mp4"

# 3. Run processing (via web dashboard)
streamlit run app.py

# 4. Or run via CLI
python3 main.py \
    --input sample_videos/input.mp4 \
    --output outputs/tracked.mp4 \
    --model yolov5m \
    --device cpu \
    --conf-thresh 0.5

# 5. View results
# Video: outputs/tracked_output.mp4
# Stats: outputs/tracked_output_results.json
```

---

## 🎯 Assignment Checklist

- ✅ Multi-object detection (YOLOv5)
- ✅ Persistent ID tracking (Hungarian + Kalman)
- ✅ Handles occlusion (motion prediction)
- ✅ Handles motion blur (Kalman filter smoothing)
- ✅ Handles scale changes (YOLOv5 multi-scale)
- ✅ Handles camera motion (centroid + IoU)
- ✅ Handles partial visibility (trail memory)
- ✅ Handles similar-looking subjects (motion history)
- ✅ Uses public videos (support for YouTube, etc.)
- ✅ Source link included (in JSON metadata)
- ✅ Complete documentation
- ✅ Runs in VS Code / Terminal

---

## 📞 Support

If you encounter issues:

1. Check the logs: `logs/` directory
2. Review console output for error messages
3. Try with a simpler test video first
4. Verify all dependencies are installed: `pip list`

---

## 📜 License

This project is provided as-is for educational purposes.

---

**Made with ❤️ using YOLOv5, OpenCV, SciPy, and Streamlit**

For assignment submission, include:
- This complete code
- Sample output video (tracked_output.mp4)
- Results JSON (tracked_output_results.json)
- Link to public video source used
