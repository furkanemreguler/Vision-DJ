"""
Konfigürasyon ayarları
"""

# Kamera Ayarları
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30

# MediaPipe Ayarları
MP_MAX_NUM_HANDS = 1
MP_MIN_DETECTION_CONFIDENCE = 0.7
MP_MIN_TRACKING_CONFIDENCE = 0.5

# Smoothing Ayarları
SMOOTHING_ALPHA = 0.3  # EMA smoothing (0=yok, 1=max)

# Jest Threshold'ları
PINCH_THRESHOLD = 0.15  # Pinch algılama eşiği
PINCH_DEBOUNCE_TIME = 0.5  # saniye

# Volume Ayarları
VOLUME_MIN = 0.0
VOLUME_MAX = 1.0

# Low-pass Filter Ayarları
CUTOFF_MIN = 100.0  # Hz
CUTOFF_MAX = 20000.0  # Hz

# Delay Ayarları
DELAY_TIME = 0.3  # saniye
DELAY_MAX_MIX = 0.7  # max wet mix

# Audio Ayarları
AUDIO_SAMPLE_RATE = 44100
AUDIO_BLOCK_SIZE = 512
AUDIO_FILE_PATH = "audio/track.wav"

# HUD Ayarları
HUD_FONT_SCALE = 0.7
HUD_FONT_THICKNESS = 2
HUD_COLOR = (0, 255, 0)  # BGR (yeşil)