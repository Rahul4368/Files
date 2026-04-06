#!/usr/bin/env python3
"""
Example usage of the Sports Tracking Pipeline
Shows different ways to use the system
"""

import os
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from main import SportTrackingPipeline
from config import VIDEO_CONFIG, DETECTION_CONFIG, TRACKING_CONFIG
from utils import download_sample_video


def example_1_basic_usage():
    """Example 1: Basic usage with default settings"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Usage")
    print("="*60 + "\n")
    
    # Ensure input video exists
    if not os.path.exists(VIDEO_CONFIG['input_path']):
        print("Error: Input video not found at", VIDEO_CONFIG['input_path'])
        print("Please add your video file or download one first\n")
        return
    
    # Create pipeline with default settings
    pipeline = SportTrackingPipeline()
    
    # Process video
    output = pipeline.process_video()
    
    if output:
        print(f"\n✓ Success! Output saved to: {output}")


def example_2_custom_settings():
    """Example 2: Using custom detection and tracking settings"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Custom Settings")
    print("="*60 + "\n")
    
    # Update configurations
    DETECTION_CONFIG['model'] = 'yolov5s'      # Smaller, faster model
    DETECTION_CONFIG['conf_threshold'] = 0.4   # Lower confidence threshold
    DETECTION_CONFIG['device'] = 'cpu'         # Use CPU
    
    TRACKING_CONFIG['max_age'] = 40            # Keep tracks longer
    TRACKING_CONFIG['min_hits'] = 2            # Faster ID assignment
    TRACKING_CONFIG['use_kalman'] = True       # Use Kalman filter
    
    VIDEO_CONFIG['max_frames'] = 300           # Process only first 300 frames
    
    print(f"Model: {DETECTION_CONFIG['model']}")
    print(f"Confidence Threshold: {DETECTION_CONFIG['conf_threshold']}")
    print(f"Max Age: {TRACKING_CONFIG['max_age']} frames")
    print(f"Min Hits: {TRACKING_CONFIG['min_hits']} frames")
    print(f"Max Frames to Process: {VIDEO_CONFIG['max_frames']}\n")
    
    if not os.path.exists(VIDEO_CONFIG['input_path']):
        print("Error: Input video not found")
        return
    
    # Create and run pipeline
    pipeline = SportTrackingPipeline()
    output = pipeline.process_video()
    
    if output:
        print(f"\n✓ Success! Output: {output}")


def example_3_compare_models():
    """Example 3: Compare different YOLOv5 model sizes"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Comparing Model Sizes")
    print("="*60 + "\n")
    
    if not os.path.exists(VIDEO_CONFIG['input_path']):
        print("Error: Input video not found")
        return
    
    models = ['yolov5n', 'yolov5s', 'yolov5m']
    
    for model in models:
        print(f"\nTesting model: {model}")
        print("-" * 40)
        
        DETECTION_CONFIG['model'] = model
        VIDEO_CONFIG['max_frames'] = 100  # Use only 100 frames for testing
        
        pipeline = SportTrackingPipeline()
        output = pipeline.process_video(
            output_path=f"outputs/tracked_{model}.mp4"
        )
        
        if output:
            print(f"✓ Completed: {output}\n")


def example_4_python_api():
    """Example 4: Using the Python API directly"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Python API Usage")
    print("="*60 + "\n")
    
    import cv2
    
    if not os.path.exists(VIDEO_CONFIG['input_path']):
        print("Error: Input video not found")
        return
    
    # Create pipeline
    pipeline = SportTrackingPipeline()
    
    # Access tracker
    tracker = pipeline.tracker
    
    # Open video
    cap = cv2.VideoCapture(VIDEO_CONFIG['input_path'])
    
    frame_count = 0
    max_frames = 50
    
    print(f"Processing first {max_frames} frames manually...\n")
    
    while frame_count < max_frames:
        ret, frame = cap.read()
        
        if not ret:
            break
        
        # Detect objects
        detections, _ = pipeline.detect_objects(frame)
        
        # Update tracker
        tracks = tracker.update(detections)
        
        print(f"Frame {frame_count}: {len(detections)} detections, "
              f"{len(tracks)} active tracks")
        
        frame_count += 1
    
    cap.release()
    
    print(f"\n✓ Processed {frame_count} frames")
    
    # Get all tracked objects
    all_tracks = tracker.get_all_tracks()
    print(f"Total objects tracked: {len(all_tracks)}")


def example_5_batch_processing():
    """Example 5: Process multiple videos"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Batch Processing Multiple Videos")
    print("="*60 + "\n")
    
    # List of video files (add your own paths)
    videos = [
        'sample_videos/video1.mp4',
        'sample_videos/video2.mp4',
        'sample_videos/video3.mp4',
    ]
    
    processed = 0
    
    for video_path in videos:
        if os.path.exists(video_path):
            print(f"\nProcessing: {video_path}")
            
            output_name = Path(video_path).stem
            output_path = f"outputs/tracked_{output_name}.mp4"
            
            VIDEO_CONFIG['input_path'] = video_path
            
            pipeline = SportTrackingPipeline()
            result = pipeline.process_video(output_path=output_path)
            
            if result:
                processed += 1
                print(f"✓ Completed: {result}")
        else:
            print(f"✗ Not found: {video_path}")
    
    print(f"\n{'='*60}")
    print(f"Processed {processed}/{len(videos)} videos")
    print(f"{'='*60}")


def example_6_download_and_process():
    """Example 6: Download video from YouTube and process"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Download and Process YouTube Video")
    print("="*60 + "\n")
    
    # Example video URLs (replace with actual sports videos)
    # NOTE: Make sure videos are public and you have rights to use them
    sample_urls = {
        'Cricket': 'https://www.youtube.com/watch?v=cricket_video_id',
        'Football': 'https://www.youtube.com/watch?v=football_video_id',
        'Basketball': 'https://www.youtube.com/watch?v=basketball_video_id',
    }
    
    print("Available public video sources:")
    for sport, url in sample_urls.items():
        print(f"  {sport}: {url}")
    
    print("\nTo download a video:")
    print("1. Find a public sports video on YouTube")
    print("2. Copy its URL")
    print("3. Uncomment the download code below and add URL\n")
    
    # Example (uncomment and add real URL):
    # video_url = "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
    # print(f"Downloading from: {video_url}")
    # download_sample_video(video_url, 'sample_videos/downloaded.mp4')
    
    # After download, process:
    # VIDEO_CONFIG['input_path'] = 'sample_videos/downloaded.mp4'
    # pipeline = SportTrackingPipeline()
    # pipeline.process_video()


def example_7_check_configuration():
    """Example 7: Display current configuration"""
    print("\n" + "="*60)
    print("EXAMPLE 7: Current Configuration")
    print("="*60 + "\n")
    
    print("VIDEO CONFIGURATION:")
    for key, value in VIDEO_CONFIG.items():
        print(f"  {key}: {value}")
    
    print("\nDETECTION CONFIGURATION:")
    for key, value in DETECTION_CONFIG.items():
        print(f"  {key}: {value}")
    
    print("\nTRACKING CONFIGURATION:")
    for key, value in TRACKING_CONFIG.items():
        print(f"  {key}: {value}")


# Main execution
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Sports Tracking Pipeline Examples'
    )
    parser.add_argument(
        'example',
        type=int,
        nargs='?',
        default=7,
        choices=[1, 2, 3, 4, 5, 6, 7],
        help='Example to run (1-7)'
    )
    
    args = parser.parse_args()
    
    examples = {
        1: example_1_basic_usage,
        2: example_2_custom_settings,
        3: example_3_compare_models,
        4: example_4_python_api,
        5: example_5_batch_processing,
        6: example_6_download_and_process,
        7: example_7_check_configuration,
    }
    
    try:
        examples[args.example]()
    except KeyError:
        print("Invalid example number")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
