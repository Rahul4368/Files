import cv2
import numpy as np
import logging
from pathlib import Path
from tqdm import tqdm

logger = logging.getLogger(__name__)


class VideoProcessor:
    """Handle video I/O and frame processing"""
    
    def __init__(self, video_path):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        logger.info(f"Video: {self.frame_count} frames @ {self.fps}fps, {self.width}x{self.height}")
    
    def read_frame(self):
        """Read next frame"""
        ret, frame = self.cap.read()
        return ret, frame
    
    def get_frame_at(self, frame_idx):
        """Get specific frame"""
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = self.cap.read()
        return ret, frame
    
    def reset(self):
        """Reset to beginning"""
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    
    def close(self):
        """Close video"""
        self.cap.release()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


class VideoWriter:
    """Write output video with tracked objects"""
    
    def __init__(self, output_path, fps, width, height, codec='mp4v'):
        self.output_path = output_path
        self.codec = cv2.VideoWriter_fourcc(*codec)
        self.writer = cv2.VideoWriter(output_path, self.codec, fps, (width, height))
        
        if not self.writer.isOpened():
            raise ValueError(f"Cannot create video writer: {output_path}")
        
        logger.info(f"Output video: {output_path} ({width}x{height} @ {fps}fps)")
    
    def write_frame(self, frame):
        """Write frame to video"""
        self.writer.write(frame)
    
    def release(self):
        """Close writer"""
        self.writer.release()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.release()


class Visualizer:
    """Visualize tracking results"""
    
    # Color palette for different IDs
    COLORS = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Cyan
        (255, 0, 255),  # Magenta
        (0, 255, 255),  # Yellow
        (128, 0, 0),    # Maroon
        (0, 128, 0),    # Dark Green
        (0, 0, 128),    # Navy
        (128, 128, 0),  # Olive
    ]
    
    @staticmethod
    def get_color(track_id):
        """Get color for track ID"""
        return Visualizer.COLORS[track_id % len(Visualizer.COLORS)]
    
    @staticmethod
    def draw_bbox(frame, bbox, track_id=None, confidence=None, color=None):
        """Draw bounding box on frame"""
        x1, y1, x2, y2 = map(int, bbox)
        
        if color is None:
            color = Visualizer.get_color(track_id) if track_id else (0, 255, 0)
        
        # Draw box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Draw ID and confidence
        if track_id is not None:
            label = f"ID: {track_id}"
            if confidence is not None:
                label += f" ({confidence:.2f})"
            
            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            cv2.rectangle(frame, (x1, y1-25), (x1+text_size[0]+5, y1), color, -1)
            cv2.putText(frame, label, (x1+2, y1-7), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    @staticmethod
    def draw_trail(frame, trail, track_id=None, color=None):
        """Draw motion trail"""
        if len(trail) < 2:
            return frame
        
        if color is None:
            color = Visualizer.get_color(track_id) if track_id else (0, 255, 0)
        
        trail_array = np.array(trail, dtype=np.int32)
        cv2.polylines(frame, [trail_array], False, color, 1)
        
        # Draw circles at intermediate points
        for point in trail[::2]:
            cv2.circle(frame, tuple(map(int, point)), 3, color, -1)
        
        return frame
    
    @staticmethod
    def draw_frame_info(frame, frame_count, fps=None, active_tracks=0):
        """Draw frame information"""
        info_text = f"Frame: {frame_count}"
        if fps:
            info_text += f" | FPS: {fps:.1f}"
        info_text += f" | Active Tracks: {active_tracks}"
        
        cv2.putText(frame, info_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        return frame


class FrameBuffer:
    """Buffer frames for batch processing"""
    
    def __init__(self, size=10):
        self.size = size
        self.frames = []
        self.frame_indices = []
    
    def add(self, frame, frame_idx):
        """Add frame to buffer"""
        self.frames.append(frame)
        self.frame_indices.append(frame_idx)
        
        if len(self.frames) >= self.size:
            return self.flush()
        return None
    
    def flush(self):
        """Return all buffered frames"""
        if not self.frames:
            return [], []
        
        frames = self.frames.copy()
        indices = self.frame_indices.copy()
        self.frames = []
        self.frame_indices = []
        
        return frames, indices


def download_sample_video(video_url, output_path='sample_videos/input.mp4'):
    """Download video from URL (requires yt-dlp)"""
    try:
        import yt_dlp
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        ydl_opts = {
            'format': 'best[height<=720]',
            'outtmpl': output_path.replace('.mp4', ''),
            'quiet': False,
        }
        
        logger.info(f"Downloading video from {video_url}...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url])
        
        logger.info(f"Video saved to {output_path}")
        return output_path
    
    except ImportError:
        logger.error("yt-dlp not installed. Install with: pip install yt-dlp")
        return None


def print_summary(tracking_results):
    """Print tracking summary"""
    print("\n" + "="*60)
    print("TRACKING SUMMARY")
    print("="*60)
    
    unique_ids = set()
    total_detections = 0
    
    for frame_data in tracking_results:
        total_detections += len(frame_data['detections'])
        unique_ids.update([t['track_id'] for t in frame_data['tracks']])
    
    print(f"Total Frames Processed: {len(tracking_results)}")
    print(f"Total Detections: {total_detections}")
    print(f"Unique Track IDs: {len(unique_ids)}")
    print(f"Average Detections per Frame: {total_detections / len(tracking_results):.2f}")
    print("="*60 + "\n")
