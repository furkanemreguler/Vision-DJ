"""
Vision katmanı: Kamera + MediaPipe el takibi
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Dict
from .config import *


class HandTracker:
    """MediaPipe ile el takibi ve jest özelliği çıkarma"""
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=MP_MAX_NUM_HANDS,
            min_detection_confidence=MP_MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=MP_MIN_TRACKING_CONFIDENCE
        )
        
        self.cap = None
        self.is_running = False
        
    def start_camera(self):
        """Kamerayı başlat"""
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
        self.is_running = True
        
    def stop_camera(self):
        """Kamerayı durdur"""
        self.is_running = False
        if self.cap:
            self.cap.release()
            
    def get_frame_and_landmarks(self) -> tuple[Optional[np.ndarray], Optional[any]]:
        """
        Bir frame al ve el landmark'larını tespit et
        
        Returns:
            (frame, hand_landmarks) tuple
        """
        if not self.cap or not self.is_running:
            return None, None
            
        ret, frame = self.cap.read()
        if not ret:
            return None, None
            
        # BGR'den RGB'ye çevir (MediaPipe RGB kullanır)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # El tespiti
        results = self.hands.process(frame_rgb)
        
        # İlk eli al (eğer varsa)
        hand_landmarks = None
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            
        return frame, hand_landmarks
    
    def draw_landmarks(self, frame: np.ndarray, hand_landmarks) -> np.ndarray:
        """Landmark'ları frame üzerine çiz"""
        if hand_landmarks:
            self.mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS
            )
        return frame
    
    def extract_features(self, hand_landmarks, frame_shape: tuple) -> Optional[Dict[str, float]]:
        """
        El landmark'larından kontrol özellikleri çıkar
        
        Returns:
            {
                'pinch_ratio': 0..1 (thumb-index mesafesi, normalize)
                'index_tip_y_inv': 0..1 (işaret parmağı Y, normalize, ters)
                'wrist_yaw': 0..1 (bilek rotasyonu, normalize)
            }
        """
        if not hand_landmarks:
            return None
            
        landmarks = hand_landmarks.landmark
        h, w = frame_shape[:2]
        
        # Landmark indeksleri
        WRIST = 0
        THUMB_TIP = 4
        INDEX_TIP = 8
        MIDDLE_MCP = 9  # Orta parmak kökü (referans için)
        
        # 1) Pinch ratio (thumb-index mesafesi)
        thumb = np.array([landmarks[THUMB_TIP].x, landmarks[THUMB_TIP].y])
        index = np.array([landmarks[INDEX_TIP].x, landmarks[INDEX_TIP].y])
        pinch_dist = np.linalg.norm(thumb - index)
        
        # Normalize (0=çok yakın, 1=çok uzak)
        # Max mesafe yaklaşık 0.3 (ekran oranında)
        pinch_ratio = np.clip(pinch_dist / 0.3, 0.0, 1.0)
        
        # 2) Index tip Y (volume için)
        # Y koordinatı ters (0=üst, 1=alt) → ters çevir
        index_y = landmarks[INDEX_TIP].y
        index_tip_y_inv = 1.0 - index_y  # 0=alt, 1=üst
        
        # 3) Wrist yaw (bilek rotasyonu)
        wrist = np.array([landmarks[WRIST].x, landmarks[WRIST].y])
        middle_mcp = np.array([landmarks[MIDDLE_MCP].x, landmarks[MIDDLE_MCP].y])
        
        # Bilek → orta parmak vektörü
        vec = middle_mcp - wrist
        angle = np.arctan2(vec[1], vec[0])  # radyan
        
        # Normalize (-π/4 .. π/4 → 0..1)
        # Sol: -π/4, orta: 0, sağ: π/4
        wrist_yaw = np.clip((angle + np.pi/4) / (np.pi/2), 0.0, 1.0)
        
        return {
            'pinch_ratio': float(pinch_ratio),
            'index_tip_y_inv': float(index_tip_y_inv),
            'wrist_yaw': float(wrist_yaw)
        }
    
    def __del__(self):
        """Cleanup"""
        self.stop_camera()
        cv2.destroyAllWindows()