"""
Mapper katmanı: Jest özelliklerini kontrol parametrelerine dönüştür
"""

import time
import numpy as np
from typing import Dict, Optional
from .config import *


class ControlMapper:
    """Jest özelliklerini smooth ve map ederek kontrol parametreleri üretir"""
    
    def __init__(self):
        # Smoothed değerler (EMA için)
        self.smooth_cutoff = 0.5
        self.smooth_volume = 0.5
        self.smooth_delay = 0.0
        
        # Play/Pause için debounce
        self.last_pinch_time = 0
        self.last_pinch_state = False
        self.is_playing = False
        
    def map_features(self, features: Optional[Dict[str, float]]) -> Dict[str, any]:
        """
        Jest özelliklerini kontrol parametrelerine map et
        
        Args:
            features: {pinch_ratio, index_tip_y_inv, wrist_yaw} veya None
            
        Returns:
            {
                'cutoff': float (Hz),
                'volume': float (0..1),
                'delay_mix': float (0..1),
                'is_playing': bool,
                'play_toggle': bool (bu frame'de toggle var mı?)
            }
        """
        if features is None:
            # El görünmüyor → mevcut değerleri koru
            return {
                'cutoff': self._cutoff_from_smooth(),
                'volume': self.smooth_volume,
                'delay_mix': self.smooth_delay,
                'is_playing': self.is_playing,
                'play_toggle': False
            }
        
        # 1) Cutoff (Low-pass filter)
        raw_cutoff_norm = features['pinch_ratio']
        self.smooth_cutoff = self._ema(self.smooth_cutoff, raw_cutoff_norm)
        cutoff_hz = self._cutoff_from_smooth()
        
        # 2) Volume
        raw_volume = features['index_tip_y_inv']
        self.smooth_volume = self._ema(self.smooth_volume, raw_volume)
        volume = np.clip(self.smooth_volume, VOLUME_MIN, VOLUME_MAX)
        
        # 3) Delay mix
        raw_delay = features['wrist_yaw']
        self.smooth_delay = self._ema(self.smooth_delay, raw_delay)
        delay_mix = np.clip(self.smooth_delay * DELAY_MAX_MIX, 0.0, DELAY_MAX_MIX)
        
        # 4) Play/Pause toggle (pinch gesture)
        play_toggle = self._detect_pinch_toggle(features['pinch_ratio'])
        if play_toggle:
            self.is_playing = not self.is_playing
        
        return {
            'cutoff': cutoff_hz,
            'volume': volume,
            'delay_mix': delay_mix,
            'is_playing': self.is_playing,
            'play_toggle': play_toggle
        }
    
    def _ema(self, old_val: float, new_val: float) -> float:
        """Exponential Moving Average"""
        alpha = SMOOTHING_ALPHA
        return alpha * new_val + (1 - alpha) * old_val
    
    def _cutoff_from_smooth(self) -> float:
        """Smooth cutoff'tan Hz'e çevir (log scale)"""
        # 0..1 → log scale (100Hz .. 20kHz)
        log_min = np.log(CUTOFF_MIN)
        log_max = np.log(CUTOFF_MAX)
        log_cutoff = log_min + self.smooth_cutoff * (log_max - log_min)
        return np.exp(log_cutoff)
    
    def _detect_pinch_toggle(self, pinch_ratio: float) -> bool:
        """
        Hızlı pinch hareketi ile play/pause toggle
        
        Logic:
        - pinch_ratio < PINCH_THRESHOLD → pinch aktif
        - Debounce: son toggle'dan beri yeterli zaman geçti mi?
        """
        current_time = time.time()
        is_pinched = pinch_ratio < PINCH_THRESHOLD
        
        # Rising edge (pinch olmadı → oldu)
        toggle = False
        if is_pinched and not self.last_pinch_state:
            if current_time - self.last_pinch_time > PINCH_DEBOUNCE_TIME:
                toggle = True
                self.last_pinch_time = current_time
        
        self.last_pinch_state = is_pinched
        return toggle
    
    def manual_toggle_play(self):
        """Manuel play/pause toggle (klavyeden)"""
        self.is_playing = not self.is_playing
        
    def reset(self):
        """Parametreleri başlangıç değerlerine sıfırla"""
        self.smooth_cutoff = 0.5
        self.smooth_volume = 0.5
        self.smooth_delay = 0.0