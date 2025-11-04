"""
Ana uygulama: Vision + Mapper + Audio entegrasyonu
"""

import cv2
import time
import numpy as np
from .vision import HandTracker
from .mapper import ControlMapper
from .audio_engine import AudioEngine
from .config import *


class VisionDJ:
    """Ana uygulama sınıfı"""
    
    def __init__(self):
        print("🎛️  Vision-DJ başlatılıyor...")
        
        # Komponentler
        self.tracker = HandTracker()
        self.mapper = ControlMapper()
        self.audio = AudioEngine()
        
        # UI state
        self.show_help = True
        
    def run(self):
        """Ana döngü"""
        try:
            # Başlat
            self.tracker.start_camera()
            self.audio.start()
            
            print("✅ Sistem hazır!")
            print("\n📋 Kontroller:")
            print("   👌 Pinch (mesafe)    → Low-pass Filter")
            print("   ✋ El yüksekliği     → Volume")
            print("   🤚 Bilek rotasyonu  → Delay Mix")
            print("   👌 Hızlı pinch      → Play/Pause")
            print("   SPACE              → Manuel Play/Pause")
            print("   R                  → Reset parametreler")
            print("   H                  → Yardımı göster/gizle")
            print("   ESC                → Çıkış\n")
            
            # Ana döngü
            while True:
                # Frame ve landmark al
                frame, hand_landmarks = self.tracker.get_frame_and_landmarks()
                
                if frame is None:
                    break
                
                # Jest özelliklerini çıkar
                features = None
                if hand_landmarks:
                    features = self.tracker.extract_features(
                        hand_landmarks, 
                        frame.shape
                    )
                
                # Control parametrelerine map et
                controls = self.mapper.map_features(features)
                
                # Audio engine'i güncelle
                self.audio.set_cutoff(controls['cutoff'])
                self.audio.set_volume(controls['volume'])
                self.audio.set_delay_mix(controls['delay_mix'])
                
                if controls['play_toggle']:
                    self.audio.toggle_play_pause()
                
                # HUD çiz
                frame = self._draw_hud(frame, hand_landmarks, controls)
                
                # Göster
                cv2.imshow('Vision-DJ', frame)
                
                # Klavye kontrolleri
                key = cv2.waitKey(1) & 0xFF
                
                if key == 27:  # ESC
                    break
                elif key == ord(' '):  # SPACE
                    self.audio.toggle_play_pause()
                    self.mapper.manual_toggle_play()
                elif key == ord('r') or key == ord('R'):
                    self.mapper.reset()
                    print("🔄 Parametreler sıfırlandı")
                elif key == ord('h') or key == ord('H'):
                    self.show_help = not self.show_help
                
        finally:
            self.cleanup()
    
    def _draw_hud(self, frame: np.ndarray, hand_landmarks, controls: dict) -> np.ndarray:
        """HUD overlay çiz"""
        # Landmark'ları çiz
        frame = self.tracker.draw_landmarks(frame, hand_landmarks)
        
        # Parametreleri göster
        h, w = frame.shape[:2]
        
        # Arka plan (sol üst köşe)
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (400, 180), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Status
        status = "▶️ PLAYING" if controls['is_playing'] else "⏸️  PAUSED"
        color = (0, 255, 0) if controls['is_playing'] else (0, 165, 255)
        cv2.putText(frame, status, (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Parametreler
        y_offset = 70
        params = [
            f"Volume:    {controls['volume']:.2f}",
            f"Cutoff:    {controls['cutoff']:.0f} Hz",
            f"Delay Mix: {controls['delay_mix']:.2f}"
        ]
        
        for i, text in enumerate(params):
            y = y_offset + i * 30
            cv2.putText(frame, text, (20, y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, HUD_COLOR, 1)
        
        # Yardım metni
        if self.show_help:
            help_y = h - 100
            cv2.putText(frame, "SPACE: Play/Pause  |  R: Reset  |  H: Hide Help  |  ESC: Quit",
                       (20, help_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # El algılanmadı uyarısı
        if hand_landmarks is None:
            warning = "Elinizi kameraya gosterin"
            text_size = cv2.getTextSize(warning, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
            text_x = (w - text_size[0]) // 2
            text_y = h - 30
            cv2.putText(frame, warning, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return frame
    
    def cleanup(self):
        """Temizlik"""
        print("\n🛑 Kapatılıyor...")
        self.tracker.stop_camera()
        self.audio.stop()
        cv2.destroyAllWindows()
        print("✅ Başarıyla kapatıldı")


def main():
    """Entry point"""
    app = VisionDJ()
    app.run()


if __name__ == "__main__":
    main()