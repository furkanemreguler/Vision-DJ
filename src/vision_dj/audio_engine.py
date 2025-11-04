"""
Audio Engine: Ses oynatma + DSP (Low-pass, Delay, Volume)
"""

import numpy as np
import sounddevice as sd
import soundfile as sf
import threading
from typing import Optional
from .config import *


class AudioEngine:
    """
    Ses motoru: WAV dosyası oynatma + real-time DSP
    """
    
    def __init__(self, audio_file: str = AUDIO_FILE_PATH):
        self.audio_file = audio_file
        self.audio_data = None
        self.sample_rate = AUDIO_SAMPLE_RATE
        self.channels = 2  # Stereo
        
        # Playback state
        self.is_playing = False
        self.playback_position = 0
        self.stream = None
        self.lock = threading.Lock()
        
        # DSP state
        self.volume = 0.5
        self.cutoff = 5000.0  # Hz
        self.delay_mix = 0.0
        
        # Low-pass filter state (per channel)
        self.lpf_state = [0.0, 0.0]
        
        # Delay buffer
        delay_samples = int(DELAY_TIME * self.sample_rate)
        self.delay_buffer = np.zeros((delay_samples, self.channels))
        self.delay_write_pos = 0
        
        # Load audio file
        self._load_audio()
        
    def _load_audio(self):
        """WAV dosyasını yükle"""
        try:
            data, sr = sf.read(self.audio_file, dtype='float32')
            
            # Mono ise stereo'ya çevir
            if len(data.shape) == 1:
                data = np.stack([data, data], axis=1)
            
            # Sample rate'i eşleştir
            if sr != self.sample_rate:
                print(f"⚠️  Uyarı: Sample rate {sr} → {self.sample_rate} dönüşümü gerekli")
                # Basit resampling (ideal değil ama çalışır)
                ratio = self.sample_rate / sr
                new_length = int(len(data) * ratio)
                data = np.array([
                    np.interp(
                        np.linspace(0, len(data), new_length),
                        np.arange(len(data)),
                        data[:, ch]
                    ) for ch in range(data.shape[1])
                ]).T
            
            self.audio_data = data
            self.channels = data.shape[1]
            print(f"✅ Audio yüklendi: {self.audio_file}")
            print(f"   Uzunluk: {len(data)/self.sample_rate:.2f}s, Channels: {self.channels}")
            
        except Exception as e:
            print(f"❌ Audio yüklenemedi: {e}")
            # Boş ses oluştur (test için)
            duration = 10.0
            self.audio_data = np.zeros((int(duration * self.sample_rate), 2))
    
    def start(self):
        """Playback stream'i başlat"""
        if self.stream is not None:
            return
            
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            blocksize=AUDIO_BLOCK_SIZE,
            callback=self._audio_callback
        )
        self.stream.start()
        print("🎵 Audio engine başlatıldı")
    
    def stop(self):
        """Stream'i durdur"""
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        print("⏸️  Audio engine durduruldu")
    
    def play(self):
        """Oynatmayı başlat"""
        with self.lock:
            self.is_playing = True
    
    def pause(self):
        """Oynatmayı duraklat"""
        with self.lock:
            self.is_playing = False
    
    def toggle_play_pause(self):
        """Play/Pause toggle"""
        with self.lock:
            self.is_playing = not self.is_playing
    
    def reset_position(self):
        """Başa sar"""
        with self.lock:
            self.playback_position = 0
    
    def set_volume(self, volume: float):
        """Volume ayarla (0..1)"""
        with self.lock:
            self.volume = np.clip(volume, 0.0, 1.0)
    
    def set_cutoff(self, cutoff_hz: float):
        """Low-pass cutoff ayarla (Hz)"""
        with self.lock:
            self.cutoff = np.clip(cutoff_hz, CUTOFF_MIN, CUTOFF_MAX)
    
    def set_delay_mix(self, mix: float):
        """Delay mix ayarla (0..1)"""
        with self.lock:
            self.delay_mix = np.clip(mix, 0.0, 1.0)
    
    def _audio_callback(self, outdata, frames, time_info, status):
        """
        sounddevice callback: Her blok için ses üret
        """
        if status:
            print(f"⚠️  Audio status: {status}")
        
        with self.lock:
            if not self.is_playing or self.audio_data is None:
                # Sessizlik
                outdata[:] = 0
                return
            
            # Playback buffer'dan oku
            start = self.playback_position
            end = start + frames
            
            # Loop (eğer sona geldiyse başa sar)
            if end >= len(self.audio_data):
                # Kalan kısmı al
                remaining = len(self.audio_data) - start
                if remaining > 0:
                    chunk = self.audio_data[start:, :]
                else:
                    chunk = np.zeros((0, self.channels))
                
                # Baştan devam et
                self.playback_position = frames - remaining
                if self.playback_position > 0:
                    chunk2 = self.audio_data[:self.playback_position, :]
                    chunk = np.vstack([chunk, chunk2])
            else:
                chunk = self.audio_data[start:end, :]
                self.playback_position = end
            
            # DSP chain
            processed = self._process_dsp(chunk)
            
            # Output'a yaz
            outdata[:len(processed)] = processed
            if len(processed) < frames:
                outdata[len(processed):] = 0
    
    def _process_dsp(self, audio: np.ndarray) -> np.ndarray:
        """
        DSP zinciri: Low-pass → Delay → Volume
        """
        # 1) Low-pass filter
        filtered = self._apply_lowpass(audio)
        
        # 2) Delay
        delayed = self._apply_delay(filtered)
        
        # 3) Volume
        output = delayed * self.volume
        
        # Clipping önle
        output = np.clip(output, -1.0, 1.0)
        
        return output
    
    def _apply_lowpass(self, audio: np.ndarray) -> np.ndarray:
        """
        Basit tek kutuplu IIR low-pass filter
        
        y[n] = α * x[n] + (1-α) * y[n-1]
        α = 2π * fc / fs  (yaklaşık)
        """
        alpha = 2.0 * np.pi * self.cutoff / self.sample_rate
        alpha = np.clip(alpha, 0.0, 1.0)
        
        output = np.zeros_like(audio)
        
        for ch in range(self.channels):
            for i in range(len(audio)):
                # IIR filter
                self.lpf_state[ch] = (
                    alpha * audio[i, ch] + (1 - alpha) * self.lpf_state[ch]
                )
                output[i, ch] = self.lpf_state[ch]
        
        return output
    
    def _apply_delay(self, audio: np.ndarray) -> np.ndarray:
        """
        Basit delay efekti (feedback yok)
        
        output = dry * (1-mix) + wet * mix
        """
        output = np.zeros_like(audio)
        
        for i in range(len(audio)):
            # Delay buffer'dan oku
            read_pos = (self.delay_write_pos - i) % len(self.delay_buffer)
            delayed_sample = self.delay_buffer[read_pos, :]
            
            # Mix: dry + wet
            dry = audio[i, :]
            wet = delayed_sample
            output[i, :] = dry * (1 - self.delay_mix) + wet * self.delay_mix
            
            # Buffer'a yaz
            self.delay_buffer[self.delay_write_pos, :] = audio[i, :]
            self.delay_write_pos = (self.delay_write_pos + 1) % len(self.delay_buffer)
        
        return output
    
    def get_status(self) -> dict:
        """Mevcut durumu döndür"""
        with self.lock:
            return {
                'is_playing': self.is_playing,
                'position': self.playback_position / self.sample_rate,
                'duration': len(self.audio_data) / self.sample_rate if self.audio_data is not None else 0,
                'volume': self.volume,
                'cutoff': self.cutoff,
                'delay_mix': self.delay_mix
            }