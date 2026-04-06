#!/usr/bin/env python3
"""Streamlit Dashboard for Sports Tracking Results"""

import streamlit as st
import cv2
import json
import os
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

st.set_page_config(
    page_title="Sports Tracking Dashboard",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🎥 Multi-Object Sports Tracking Dashboard")

# Sidebar
st.sidebar.header("Configuration")

# Input/Output paths
col1, col2 = st.sidebar.columns(2)
with col1:
    st.subheader("📂 Paths")

input_video = st.sidebar.text_input(
    "Input Video Path",
    value="sample_videos/input.mp4",
    help="Path to input video file"
)

output_video = st.sidebar.text_input(
    "Output Video Path",
    value="outputs/tracked_output.mp4",
    help="Path to save tracked output video"
)

# Detection settings
st.sidebar.subheader("🔍 Detection Settings")

model_size = st.sidebar.selectbox(
    "YOLOv5 Model Size",
    options=["n", "s", "m", "l", "x"],
    index=2,
    help="Larger models are more accurate but slower"
)

conf_threshold = st.sidebar.slider(
    "Confidence Threshold",
    min_value=0.1,
    max_value=0.9,
    value=0.5,
    step=0.05
)

# Tracking settings
st.sidebar.subheader("📍 Tracking Settings")

max_age = st.sidebar.slider(
    "Max Age (frames)",
    min_value=5,
    max_value=100,
    value=30,
    help="Max frames to keep track without detection"
)

min_hits = st.sidebar.slider(
    "Min Hits (frames)",
    min_value=1,
    max_value=10,
    value=3,
    help="Min detections before assigning permanent ID"
)

use_kalman = st.sidebar.checkbox(
    "Use Kalman Filter",
    value=True,
    help="Use Kalman filter for motion prediction"
)

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📹 Processing",
    "📊 Results Analysis",
    "📈 Statistics",
    "ℹ️ Information"
])

# ============ TAB 1: PROCESSING ============
with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚀 Start Processing")
        
        if st.button("▶️ Run Detection & Tracking", key="process_btn", use_container_width=True):
            with st.spinner("Processing video... This may take a while"):
                try:
                    from main import SportTrackingPipeline
                    from config import VIDEO_CONFIG, DETECTION_CONFIG, TRACKING_CONFIG
                    
                    # Update configs
                    VIDEO_CONFIG['input_path'] = input_video
                    VIDEO_CONFIG['output_path'] = output_video
                    
                    DETECTION_CONFIG['model'] = f'yolov5{model_size}'
                    DETECTION_CONFIG['conf_threshold'] = conf_threshold
                    
                    TRACKING_CONFIG['max_age'] = max_age
                    TRACKING_CONFIG['min_hits'] = min_hits
                    TRACKING_CONFIG['use_kalman'] = use_kalman
                    
                    # Run pipeline
                    pipeline = SportTrackingPipeline()
                    output = pipeline.process_video()
                    
                    st.success(f"✓ Processing complete! Output: {output}")
                    
                except Exception as e:
                    st.error(f"✗ Error: {str(e)}")
    
    with col2:
        st.subheader("📋 Input Video Info")
        
        if os.path.exists(input_video):
            try:
                cap = cv2.VideoCapture(input_video)
                fps = cap.get(cv2.CAP_PROP_FPS)
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                duration = frame_count / fps if fps > 0 else 0
                
                info_data = {
                    'Property': ['Resolution', 'FPS', 'Total Frames', 'Duration'],
                    'Value': [f'{width}x{height}', f'{fps:.1f}', frame_count, f'{duration:.1f}s']
                }
                
                st.table(pd.DataFrame(info_data))
                
                # Show first frame
                ret, frame = cap.read()
                if ret:
                    st.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), 
                            caption="First Frame", use_column_width=True)
                
                cap.release()
            
            except Exception as e:
                st.error(f"Error reading video: {e}")
        else:
            st.warning(f"Video not found: {input_video}")
    
    # Video preview section
    st.divider()
    st.subheader("🎬 Video Preview")
    
    if os.path.exists(output_video):
        st.info("✓ Tracked output video is ready!")
        col1, col2 = st.columns(2)
        
        with col1:
            st.video(output_video)
        
        with col2:
            st.subheader("Video Stats")
            try:
                cap = cv2.VideoCapture(output_video)
                fps = cap.get(cv2.CAP_PROP_FPS)
                frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                duration = frame_count / fps if fps > 0 else 0
                
                stats = {
                    'FPS': f"{fps:.1f}",
                    'Frames': frame_count,
                    'Duration': f"{duration:.1f}s",
                    'File Size': f"{os.path.getsize(output_video) / 1024 / 1024:.1f} MB"
                }
                
                for key, value in stats.items():
                    st.metric(key, value)
                
                cap.release()
            except:
                st.warning("Could not read output video stats")
    else:
        st.info("👉 Run processing to generate tracked output video")


# ============ TAB 2: RESULTS ANALYSIS ============
with tab2:
    st.subheader("📊 Tracking Results")
    
    results_json = output_video.replace('.mp4', '_results.json')
    
    if os.path.exists(results_json):
        try:
            with open(results_json, 'r') as f:
                results = json.load(f)
            
            metadata = results.get('metadata', {})
            frames = results.get('frames', [])
            
            # Metadata
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Frames", metadata.get('frame_count', 'N/A'))
            with col2:
                st.metric("Unique Tracks", 
                         len(set(t['track_id'] for f in frames for t in f['tracks'])))
            with col3:
                avg_detections = np.mean([f['detections'] for f in frames]) if frames else 0
                st.metric("Avg Detections/Frame", f"{avg_detections:.1f}")
            with col4:
                st.metric("Processing Date", metadata.get('timestamp', 'N/A')[:10])
            
            st.divider()
            
            # Frame-by-frame analysis
            st.subheader("📈 Frame-by-Frame Analysis")
            
            frame_df = pd.DataFrame([
                {
                    'Frame': f['frame_idx'],
                    'Detections': f['detections'],
                    'Active Tracks': f['active_tracks']
                }
                for f in frames
            ])
            
            if not frame_df.empty:
                # Charts
                col1, col2 = st.columns(2)
                
                with col1:
                    fig, ax = plt.subplots(figsize=(10, 4))
                    ax.plot(frame_df['Frame'], frame_df['Detections'], 
                           marker='o', linewidth=2, color='#1f77b4', label='Detections')
                    ax.plot(frame_df['Frame'], frame_df['Active Tracks'], 
                           marker='s', linewidth=2, color='#ff7f0e', label='Active Tracks')
                    ax.set_xlabel('Frame Number')
                    ax.set_ylabel('Count')
                    ax.set_title('Detections & Active Tracks Over Time')
                    ax.legend()
                    ax.grid(True, alpha=0.3)
                    st.pyplot(fig, use_container_width=True)
                
                with col2:
                    fig, ax = plt.subplots(figsize=(10, 4))
                    ax.fill_between(frame_df['Frame'], frame_df['Active Tracks'], 
                                   alpha=0.3, color='#2ca02c', label='Active Tracks')
                    ax.plot(frame_df['Frame'], frame_df['Active Tracks'], 
                           color='#2ca02c', linewidth=2, marker='o')
                    ax.set_xlabel('Frame Number')
                    ax.set_ylabel('Number of Active Tracks')
                    ax.set_title('Active Tracks Timeline')
                    ax.legend()
                    ax.grid(True, alpha=0.3)
                    st.pyplot(fig, use_container_width=True)
                
                # Data table
                st.subheader("Frame Details")
                st.dataframe(frame_df, use_container_width=True, hide_index=True)
            
        except Exception as e:
            st.error(f"Error loading results: {e}")
    else:
        st.info("👉 Run processing to generate results JSON")


# ============ TAB 3: STATISTICS ============
with tab3:
    st.subheader("📈 Tracking Statistics")
    
    if os.path.exists(results_json):
        try:
            with open(results_json, 'r') as f:
                results = json.load(f)
            
            frames = results.get('frames', [])
            
            if frames:
                # Track statistics
                track_stats = {}
                for frame_data in frames:
                    for track in frame_data['tracks']:
                        track_id = track['track_id']
                        if track_id not in track_stats:
                            track_stats[track_id] = {
                                'frames_seen': 0,
                                'avg_confidence': [],
                                'total_distance': 0
                            }
                        
                        track_stats[track_id]['frames_seen'] += 1
                        track_stats[track_id]['avg_confidence'].append(track['confidence'])
                
                # Process statistics
                for track_id in track_stats:
                    confs = track_stats[track_id]['avg_confidence']
                    track_stats[track_id]['avg_confidence'] = np.mean(confs) if confs else 0
                
                # Display statistics
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Track Duration Distribution")
                    durations = [stats['frames_seen'] for stats in track_stats.values()]
                    
                    fig, ax = plt.subplots(figsize=(8, 5))
                    ax.hist(durations, bins=20, color='#1f77b4', edgecolor='black', alpha=0.7)
                    ax.set_xlabel('Frames Tracked')
                    ax.set_ylabel('Number of Tracks')
                    ax.set_title('Distribution of Track Durations')
                    ax.grid(True, alpha=0.3, axis='y')
                    st.pyplot(fig, use_container_width=True)
                
                with col2:
                    st.subheader("Average Confidence Distribution")
                    confidences = [stats['avg_confidence'] for stats in track_stats.values()]
                    
                    fig, ax = plt.subplots(figsize=(8, 5))
                    ax.hist(confidences, bins=20, color='#ff7f0e', edgecolor='black', alpha=0.7)
                    ax.set_xlabel('Average Confidence')
                    ax.set_ylabel('Number of Tracks')
                    ax.set_title('Distribution of Average Confidence Scores')
                    ax.grid(True, alpha=0.3, axis='y')
                    st.pyplot(fig, use_container_width=True)
                
                # Track details table
                st.subheader("Track Details")
                
                track_df = pd.DataFrame([
                    {
                        'Track ID': track_id,
                        'Frames Seen': stats['frames_seen'],
                        'Avg Confidence': f"{stats['avg_confidence']:.3f}",
                        'Duration (s)': f"{stats['frames_seen'] / results['metadata'].get('fps', 30):.2f}"
                    }
                    for track_id, stats in sorted(track_stats.items(), 
                                                 key=lambda x: x[1]['frames_seen'], 
                                                 reverse=True)
                ])
                
                st.dataframe(track_df, use_container_width=True, hide_index=True)
        
        except Exception as e:
            st.error(f"Error computing statistics: {e}")
    else:
        st.info("👉 Run processing to generate results")


# ============ TAB 4: INFORMATION ============
with tab4:
    st.subheader("📖 About This Project")
    
    info_text = """
    ## Multi-Object Detection and Tracking System
    
    This system detects and tracks multiple moving objects in sports/event videos with persistent ID assignment.
    
    ### Key Features:
    
    **Detection**
    - YOLOv5 object detection (5 model sizes available)
    - Configurable confidence threshold
    - Real-time inference
    
    **Tracking**
    - Hungarian Algorithm for optimal assignment
    - Kalman Filter for motion prediction
    - Centroid-based distance calculation
    - IoU-based matching
    
    **Robustness**
    - Handles occlusion
    - Manages camera motion
    - Supports partial visibility
    - Similar-looking object differentiation
    
    ### Configuration:
    
    - **max_age**: Frames to keep track without detection
    - **min_hits**: Detections needed for permanent ID
    - **iou_threshold**: IoU threshold for matching
    - **max_distance**: Pixel distance for centroid matching
    - **use_kalman**: Enable Kalman filter prediction
    
    ### Output:
    
    - Tracked video with bounding boxes and IDs
    - Motion trails for each object
    - JSON results with frame-by-frame data
    - Statistics and analytics
    
    ### Technology Stack:
    
    - YOLOv5 for detection
    - OpenCV for video processing
    - SciPy for optimization
    - Streamlit for visualization
    """
    
    st.markdown(info_text)
    
    st.divider()
    
    st.subheader("🎬 Supported Video Sources")
    
    sources = {
        "Sports": ["Cricket", "Football", "Basketball", "Volleyball", "Tennis"],
        "Events": ["Marathon", "Race Events", "Public Gatherings", "Crowd Videos"],
        "Other": ["Any video with multiple moving objects"]
    }
    
    for category, items in sources.items():
        st.write(f"**{category}:**")
        for item in items:
            st.write(f"  - {item}")


# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: gray; font-size: 0.85em;'>
    <p>Multi-Object Detection & Tracking Dashboard v1.0</p>
    <p>Made with ❤️ using YOLOv5, OpenCV & Streamlit</p>
</div>
""", unsafe_allow_html=True)
