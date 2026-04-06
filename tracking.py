import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KalmanFilter:
    """Simple Kalman Filter for tracking object motion"""
    
    def __init__(self, dt=1.0):
        self.dt = dt
        # State: [x, y, vx, vy]
        self.state = np.array([0, 0, 0, 0], dtype=np.float32)
        self.covariance = np.eye(4) * 1000
        
        # Process noise
        self.Q = np.eye(4) * 0.1
        # Measurement noise
        self.R = np.eye(2) * 1.0
        
    def predict(self):
        """Predict next state"""
        # State transition matrix
        F = np.array([
            [1, 0, self.dt, 0],
            [0, 1, 0, self.dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)
        
        self.state = F @ self.state
        self.covariance = F @ self.covariance @ F.T + self.Q
        return self.state[:2]
    
    def update(self, measurement):
        """Update with measurement (x, y)"""
        # Measurement matrix
        H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], dtype=np.float32)
        
        z = np.array(measurement, dtype=np.float32)
        y = z - (H @ self.state)  # Innovation
        
        S = H @ self.covariance @ H.T + self.R
        K = self.covariance @ H.T @ np.linalg.inv(S)  # Kalman gain
        
        self.state = self.state + (K @ y)
        self.covariance = (np.eye(4) - K @ H) @ self.covariance


class Track:
    """Represents a tracked object"""
    
    _id_counter = 1
    
    def __init__(self, bbox, confidence, use_kalman=True):
        self.track_id = Track._id_counter
        Track._id_counter += 1
        
        self.bbox = bbox  # [x1, y1, x2, y2]
        self.confidence = confidence
        self.age = 0
        self.hits = 1
        self.missed = 0
        
        self.centroid = self._get_centroid(bbox)
        self.trail = [self.centroid]
        
        self.use_kalman = use_kalman
        if use_kalman:
            self.kalman = KalmanFilter()
            self.kalman.state = np.array([self.centroid[0], self.centroid[1], 0, 0], dtype=np.float32)
    
    @staticmethod
    def _get_centroid(bbox):
        """Calculate centroid from bounding box [x1, y1, x2, y2]"""
        x1, y1, x2, y2 = bbox
        return ((x1 + x2) / 2, (y1 + y2) / 2)
    
    def predict(self):
        """Predict next position"""
        if self.use_kalman:
            self.centroid = tuple(self.kalman.predict()[:2])
        return self.centroid
    
    def update(self, bbox, confidence):
        """Update track with new detection"""
        self.bbox = bbox
        self.confidence = confidence
        self.centroid = self._get_centroid(bbox)
        self.hits += 1
        self.missed = 0
        self.age += 1
        
        self.trail.append(self.centroid)
        if len(self.trail) > 50:  # Keep last 50 positions
            self.trail.pop(0)
        
        if self.use_kalman:
            self.kalman.update(self.centroid)
    
    def mark_missed(self):
        """Mark as missed in this frame"""
        self.missed += 1
        self.age += 1
    
    def get_state(self):
        """Get track state"""
        return {
            'track_id': self.track_id,
            'bbox': self.bbox,
            'centroid': self.centroid,
            'confidence': self.confidence,
            'hits': self.hits,
            'age': self.age,
            'trail': self.trail[-10:]  # Last 10 positions for visualization
        }


class Tracker:
    """Multi-Object Tracker with ID persistence"""
    
    def __init__(self, max_age=30, min_hits=3, iou_threshold=0.3, 
                 max_distance=50, use_kalman=True):
        self.tracks = []
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.max_distance = max_distance
        self.use_kalman = use_kalman
        self.frame_count = 0
    
    @staticmethod
    def _iou(box1, box2):
        """Calculate Intersection over Union"""
        x1_min, y1_min, x1_max, y1_max = box1
        x2_min, y2_min, x2_max, y2_max = box2
        
        inter_xmin = max(x1_min, x2_min)
        inter_ymin = max(y1_min, y2_min)
        inter_xmax = min(x1_max, x2_max)
        inter_ymax = min(y1_max, y2_max)
        
        if inter_xmax < inter_xmin or inter_ymax < inter_ymin:
            return 0.0
        
        inter_area = (inter_xmax - inter_xmin) * (inter_ymax - inter_ymin)
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0
    
    def _match_detections(self, detections):
        """Match detections to existing tracks using IoU and centroid distance"""
        if len(self.tracks) == 0:
            return list(range(len(detections))), [], list(range(len(detections)))
        
        # Calculate cost matrix
        cost_matrix = np.zeros((len(self.tracks), len(detections)))
        
        for t_idx, track in enumerate(self.tracks):
            for d_idx, detection in enumerate(detections):
                bbox, conf = detection
                
                # IoU-based cost
                iou = self._iou(track.bbox, bbox)
                iou_cost = 1 - iou if iou > 0 else 1.0
                
                # Centroid distance cost
                centroid_dist = np.linalg.norm(
                    np.array(track.centroid) - np.array(Track._get_centroid(bbox))
                )
                dist_cost = min(centroid_dist / self.max_distance, 1.0)
                
                # Combined cost
                cost_matrix[t_idx, d_idx] = 0.7 * iou_cost + 0.3 * dist_cost
        
        # Hungarian algorithm for optimal assignment
        track_indices, detection_indices = linear_sum_assignment(cost_matrix)
        
        unmatched_tracks = []
        unmatched_detections = list(range(len(detections)))
        
        for t_idx, d_idx in zip(track_indices, detection_indices):
            if cost_matrix[t_idx, d_idx] < 0.5:  # Threshold for good match
                unmatched_detections.remove(d_idx)
            else:
                unmatched_tracks.append(t_idx)
        
        unmatched_tracks = [i for i in range(len(self.tracks)) 
                          if i not in track_indices] + unmatched_tracks
        
        return list(zip(track_indices, detection_indices)), unmatched_tracks, unmatched_detections
    
    def update(self, detections):
        """Update tracks with new detections
        detections: list of (bbox, confidence)
        """
        self.frame_count += 1
        
        # Predict positions
        for track in self.tracks:
            track.predict()
        
        # Match detections to tracks
        matched, unmatched_tracks, unmatched_detections = self._match_detections(detections)
        
        # Update matched tracks
        for track_idx, det_idx in matched:
            bbox, conf = detections[det_idx]
            self.tracks[track_idx].update(bbox, conf)
        
        # Mark unmatched tracks
        for track_idx in unmatched_tracks:
            self.tracks[track_idx].mark_missed()
        
        # Create new tracks for unmatched detections
        for det_idx in unmatched_detections:
            bbox, conf = detections[det_idx]
            new_track = Track(bbox, conf, use_kalman=self.use_kalman)
            self.tracks.append(new_track)
        
        # Remove dead tracks
        self.tracks = [t for t in self.tracks 
                      if t.age < self.max_age or t.hits >= self.min_hits]
        
        return self.get_active_tracks()
    
    def get_active_tracks(self):
        """Get tracks that have been confirmed (min_hits reached)"""
        return [t for t in self.tracks if t.hits >= self.min_hits]
    
    def get_all_tracks(self):
        """Get all tracks including unconfirmed ones"""
        return self.tracks
    
    def reset(self):
        """Reset tracker"""
        self.tracks = []
        self.frame_count = 0
        Track._id_counter = 1
