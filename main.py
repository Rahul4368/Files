#!/usr/bin/env python3
"""
Multi-Object Detection and Persistent ID Tracking in Public Sports/Event Footage
YOLOv5 + Kalman Filter + Hungarian Algorithm for Object Tracking
"""

import cv2
import torch
import yolov5
import logging
import json
from pathlib import Path
from datetime import datetime

from config import VIDEO_CONFIG, DETECTION_CONFIG, TRACKING_CONFIG, VISUALIZATION_CONFIG, LABELS_CONFIG
from tracking import Tracker
from utils import VideoProcessor, VideoWriter, Visualizer, print_summary

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SportTrackingPipeline:
    """Complete pipeline for detection and tracking in sports videos"""
    
    def __init__(self, config=None):
        self.video_config = config.get('video', VIDEO_CONFIG) if config else VIDEO_CONFIG
        self.detection_config = config.get('detection', DETECTION_CONFIG) if config else DETECTION_CONFIG
        self.tracking_config = config.get('tracking', TRACKING_CONFIG) if config else TRACKING_CONFIG
        self.viz_config = config.get('viz', VISUALIZATION_CONFIG) if config else VISUALIZATION_CONFIG
        
        # Initialize detector
        self.detector = self._initialize_detector()
        
        # Initialize tracker
        self.tracker = Tracker(
            max_age=self.tracking_config['max_age'],
            min_hits=self.tracking_config['min_hits'],
            iou_threshold=self.tracking_config['iou_threshold'],
            max_distance=self.tracking_config['max_distance'],
            use_kalman=self.tracking_config['use_kalman']
        )
        
        self.results = {
            'metadata': {},
            'frames': []
        }
    
    def _initialize_detector(self):
        """Initialize YOLOv5 detector"""
        logger.info(f"Loading YOLOv5 model: {self.detection_config['model']}")
        
        try:
            model = yolov5.load(
                f"yolov5{self.detection_config['model'][-1]}.pt"
            )
            model.conf = self.detection_config['conf_threshold']
            model.iou = self.detection_config['iou_threshold']
            
            if self.detection_config['device'] == 'cuda' and torch.cuda.is_available():
                model.to('cuda')
                logger.info("Using CUDA for inference")
            else:
                model.to('cpu')
                logger.info("Using CPU for inference")
            
            return model
        
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def detect_objects(self, frame):
        """Detect objects in frame using YOLOv5"""
        results = self.detector(frame)
        
        detections = []
        for *xyxy, conf, cls in results.xyxy[0]:
            x1, y1, x2, y2 = map(float, xyxy)
            confidence = float(conf)
            
            bbox = [x1, y1, x2, y2]
            detections.append((bbox, confidence))
        
        return detections, results
    
    def process_video(self, video_path=None, output_path=None, save_results=True):
        """Process video for detection and tracking"""
        
        video_path = video_path or self.video_config['input_path']
        output_path = output_path or self.video_config['output_path']
        
        logger.info(f"\n{'='*60}")
        logger.info(f"PROCESSING VIDEO: {video_path}")
        logger.info(f"{'='*60}\n")
        
        # Open video
        try:
            video = VideoProcessor(video_path)
        except Exception as e:
            logger.error(f"Error opening video: {e}")
            return None
        
        # Create output video writer
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        writer = VideoWriter(
            output_path,
            video.fps,
            video.width,
            video.height
        )
        
        frame_idx = 0
        max_frames = self.video_config['max_frames'] or video.frame_count
        sample_rate = self.video_config['sample_rate']
        
        # Store metadata
        self.results['metadata'] = {
            'source_video': str(video_path),
            'output_video': str(output_path),
            'fps': video.fps,
            'frame_count': video.frame_count,
            'width': video.width,
            'height': video.height,
            'sample_rate': sample_rate,
            'detection_model': self.detection_config['model'],
            'tracking_config': self.tracking_config,
            'timestamp': datetime.now().isoformat()
        }
        
        # Process frames
        pbar = tqdm(total=min(max_frames, video.frame_count), desc="Processing")
        
        while frame_idx < min(max_frames, video.frame_count):
            ret, frame = video.read_frame()
            
            if not ret:
                break
            
            # Process every nth frame
            if frame_idx % sample_rate == 0:
                # Detect objects
                detections, yolo_results = self.detect_objects(frame)
                
                # Track objects
                active_tracks = self.tracker.update(detections)
                
                # Visualize
                frame_annotated = self.visualize_frame(
                    frame.copy(),
                    active_tracks,
                    frame_idx,
                    video.fps
                )
                
                # Store results
                frame_data = {
                    'frame_idx': frame_idx,
                    'detections': len(detections),
                    'active_tracks': len(active_tracks),
                    'tracks': [t.get_state() for t in active_tracks]
                }
                self.results['frames'].append(frame_data)
            else:
                frame_annotated = frame
            
            # Write output frame
            writer.write_frame(frame_annotated)
            
            frame_idx += 1
            pbar.update(1)
        
        pbar.close()
        
        # Cleanup
        video.close()
        writer.release()
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Video processing complete!")
        logger.info(f"Output saved to: {output_path}")
        logger.info(f"{'='*60}\n")
        
        # Print summary
        print_summary(self.results['frames'])
        
        # Save results JSON
        if save_results:
            results_path = str(output_path).replace('.mp4', '_results.json')
            self._save_results(results_path)
        
        return output_path
    
    def visualize_frame(self, frame, tracks, frame_idx, fps):
        """Annotate frame with tracking results"""
        
        # Draw tracks
        for track in tracks:
            bbox = track.bbox
            track_id = track.track_id
            confidence = track.confidence
            trail = track.trail
            
            color = Visualizer.get_color(track_id)
            
            if self.viz_config['draw_boxes']:
                Visualizer.draw_bbox(frame, bbox, track_id, confidence, color)
            
            if self.viz_config['draw_trails']:
                Visualizer.draw_trail(frame, trail, track_id, color)
        
        # Draw frame info
        Visualizer.draw_frame_info(frame, frame_idx, fps, len(tracks))
        
        return frame
    
    def _save_results(self, output_path):
        """Save tracking results to JSON"""
        logger.info(f"Saving results to: {output_path}")
        
        # Serialize trails (convert tuples to lists for JSON)
        serializable_results = {
            'metadata': self.results['metadata'],
            'frames': []
        }
        
        for frame_data in self.results['frames']:
            frame_copy = frame_data.copy()
            frame_copy['tracks'] = []
            
            for track in frame_data['tracks']:
                track_copy = track.copy()
                track_copy['centroid'] = list(track_copy['centroid'])
                track_copy['trail'] = [list(p) for p in track_copy['trail']]
                frame_copy['tracks'].append(track_copy)
            
            serializable_results['frames'].append(frame_copy)
        
        with open(output_path, 'w') as f:
            json.dump(serializable_results, f, indent=2)


def main():
    """Main entry point"""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Multi-Object Detection and Tracking in Sports Videos'
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        default=VIDEO_CONFIG['input_path'],
        help='Input video path'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        default=VIDEO_CONFIG['output_path'],
        help='Output video path'
    )
    parser.add_argument(
        '--model', '-m',
        type=str,
        default=DETECTION_CONFIG['model'],
        choices=['yolov5n', 'yolov5s', 'yolov5m', 'yolov5l', 'yolov5x'],
        help='YOLOv5 model size'
    )
    parser.add_argument(
        '--device', '-d',
        type=str,
        default=DETECTION_CONFIG['device'],
        choices=['cpu', 'cuda'],
        help='Device to use for inference'
    )
    parser.add_argument(
        '--conf-thresh',
        type=float,
        default=DETECTION_CONFIG['conf_threshold'],
        help='Confidence threshold for detections'
    )
    parser.add_argument(
        '--max-frames',
        type=int,
        default=VIDEO_CONFIG['max_frames'],
        help='Maximum frames to process (None for all)'
    )
    
    args = parser.parse_args()
    
    # Update configs
    DETECTION_CONFIG['model'] = args.model
    DETECTION_CONFIG['device'] = args.device
    DETECTION_CONFIG['conf_threshold'] = args.conf_thresh
    VIDEO_CONFIG['input_path'] = args.input
    VIDEO_CONFIG['output_path'] = args.output
    VIDEO_CONFIG['max_frames'] = args.max_frames
    
    # Run pipeline
    try:
        pipeline = SportTrackingPipeline()
        output = pipeline.process_video()
        logger.info(f"✓ Success! Output: {output}")
        return 0
    
    except Exception as e:
        logger.error(f"✗ Error: {e}", exc_info=True)
        return 1


if __name__ == '__main__':
    exit(main())
