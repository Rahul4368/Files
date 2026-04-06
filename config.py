# Configuration file for Multi-Object Detection and Tracking

import os

# ============ VIDEO CONFIGURATION ============
VIDEO_CONFIG = {
    'input_path': 'sample_videos/input.mp4',
    'output_path': 'outputs/tracked_output.mp4',
    'sample_rate': 1,  # Process every nth frame
    'max_frames': None,  # None = all frames
    'confidence_threshold': 0.5,
    'iou_threshold': 0.45,
}

# ============ DETECTION CONFIGURATION ============
DETECTION_CONFIG = {
    'model': 'yolov5m',  # yolov5n, yolov5s, yolov5m, yolov5l
    'device': 'cpu',  # 'cuda' or 'cpu'
    'imgsz': 416,
    'conf_threshold': 0.5,
    'iou_threshold': 0.45,
}

# ============ TRACKING CONFIGURATION ============
TRACKING_CONFIG = {
    'max_age': 30,  # Frames to keep track without detection
    'min_hits': 3,  # Min detections before assigning ID
    'iou_threshold': 0.3,
    'max_distance': 50,  # Max pixel distance for matching
    'use_kalman': True,
}

# ============ VISUALIZATION CONFIGURATION ============
VISUALIZATION_CONFIG = {
    'draw_boxes': True,
    'draw_ids': True,
    'draw_trails': True,
    'trail_length': 30,
    'box_thickness': 2,
    'text_thickness': 1,
    'text_scale': 0.6,
}

# ============ LABELS CONFIGURATION ============
LABELS_CONFIG = {
    'person': 0,
    'sports_ball': 1,
    'all_objects': None,  # Track all detected objects
}

# ============ PUBLIC SPORTS VIDEO SOURCES ============
PUBLIC_VIDEOS = {
    'cricket_example': 'https://www.youtube.com/watch?v=cricket_match',
    'football_example': 'https://www.youtube.com/watch?v=football_match',
    'basketball_example': 'https://www.youtube.com/watch?v=basketball_game',
    'generic_crowd': 'https://www.youtube.com/watch?v=crowd_footage',
}

# ============ DIRECTORIES ============
os.makedirs('sample_videos', exist_ok=True)
os.makedirs('outputs', exist_ok=True)
os.makedirs('logs', exist_ok=True)

print("Configuration loaded successfully!")
