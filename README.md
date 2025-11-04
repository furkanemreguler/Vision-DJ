# 🎵 Vision-DJ

**El hareketleriyle DJ kontrolü!** Control a DJ mixer with hand gestures in the air using computer vision.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)](https://google.github.io/mediapipe/)

---

## 🚀 HOW TO START THE PROGRAM

### ⚡ FIRST TIME SETUP (Do Once)

```bash
# 1. Navigate to project folder
cd vision-dj

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate virtual environment
source venv/bin/activate     # macOS/Linux
# OR
venv\Scripts\activate        # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Add your music file
# Put a .wav file named "track.wav" in the audio/ folder
# The file should be at: audio/track.wav
```

---

### ▶️ HOW TO RUN (Every Time)

```bash
# 1. Go to project folder
cd vision-dj

# 2. Activate virtual environment
source venv/bin/activate     # macOS/Linux
# OR
venv\Scripts\activate        # Windows

# 3. Run the program (METHOD 1 - RECOMMENDED)
python -m src.vision_dj.main

# OR METHOD 2 (if above doesn't work):
cd src/vision_dj
python main.py
```

---

### 🎯 QUICK START COMMAND

```bash
cd vision-dj
source venv/bin/activate
python -m src.vision_dj.main
```

---

## 🌟 Features

- 🎚️ **Low-Pass Filter Control**: Pinch distance controls the cutoff frequency (tone)
- 🔊 **Volume Control**: Hand height controls master volume
- ⏱️ **Delay Effect**: Wrist rotation controls delay/echo amount
- 👌 **Play/Pause**: Quick pinch gesture to start/stop music
- 🎮 **Real-Time DSP**: Live audio processing with smooth parameter changes
- 🖐️ **Hand Tracking**: MediaPipe-powered gesture recognition
- 📊 **Visual Feedback**: On-screen HUD showing all parameters

---

## 📁 Project Structure

```
vision-dj/
├── venv/                    # Virtual environment (you create this)
├── src/
│   └── vision_dj/
│       ├── __init__.py      # Package info
│       ├── main.py          # Entry point - START HERE
│       ├── audio_engine.py  # Audio playback + DSP effects
│       ├── config.py        # Configuration settings
│       ├── mapper.py        # Maps gestures to audio parameters
│       └── vision.py        # Hand tracking with MediaPipe
├── audio/
│   └── track.wav           # Your music file (ADD THIS!)
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md               # This file
```

---

## 🎮 How to Use

### 📷 Camera Setup

1. **Start the program** - Two windows appear:
   - Camera feed with hand tracking
   - Status overlay showing parameters

2. **Position yourself:**
   - Sit 1-2 feet from camera
   - Good lighting is essential
   - Plain background helps detection

3. **Show your hand:**
   - Palm facing camera
   - Spread fingers
   - Green skeleton appears on your hand

---

### 🎛️ Gesture Controls

#### 👌 **PINCH DISTANCE** → Low-Pass Filter (Cutoff)

**How it works:**
- Bring thumb tip and index finger tip together
- Distance between them controls filter frequency

**Effect:**
- **Close together** (pinch tight) → Low cutoff (100 Hz) → Muffled, dark sound
- **Far apart** (fingers spread) → High cutoff (20 kHz) → Bright, open sound

**Try it:**
```
1. Spread thumb and index apart → Bright sound
2. Slowly bring them together → Sound gets darker
3. Touch tips together → Very muffled (like telephone)
```

---

#### ✋ **HAND HEIGHT** → Volume

**How it works:**
- Index finger tip vertical position controls volume

**Effect:**
- **Hand UP** → Louder (volume = 1.0)
- **Hand DOWN** → Quieter (volume = 0.0)

**Try it:**
```
1. Raise hand high → Maximum volume
2. Lower hand down → Volume decreases
3. Hand at bottom → Silent
```

---

#### 🤚 **WRIST ROTATION** → Delay Mix

**How it works:**
- Wrist angle (yaw) controls delay/echo amount

**Effect:**
- **Wrist rotated LEFT** → No delay (dry signal)
- **Wrist rotated RIGHT** → More delay/echo
- **Max right** → 70% wet mix (lots of echo)

**Try it:**
```
1. Keep wrist straight → Clean sound
2. Rotate wrist right → Echo appears
3. Rotate more → More repeats
```

---

#### 👌 **QUICK PINCH** → Play/Pause Toggle

**How it works:**
- Quick pinch gesture (touch thumb + index briefly)
- Triggers play/pause toggle

**Try it:**
```
1. Music paused → Quick pinch → Music starts ▶️
2. Music playing → Quick pinch → Music pauses ⏸️
```

**Note:** Gesture has 0.5s debounce to prevent accidental triggers

---

## 🎚️ Audio Effects Explained

### 🎛️ LOW-PASS FILTER (Cutoff Frequency)

**What it does:**
- Filters out high frequencies above the cutoff point
- Changes the tone/brightness of the sound

**Range:** 100 Hz - 20,000 Hz (logarithmic scale)

**Examples:**
- **20,000 Hz** → Full spectrum (no filtering)
- **5,000 Hz** → Natural sound
- **1,000 Hz** → Dark, warm sound
- **500 Hz** → "Telephone" effect
- **100 Hz** → Very muffled, only bass

---

### 🔊 VOLUME

**What it does:**
- Controls master output level

**Range:** 0.0 - 1.0

**Note:** Volume change is smoothed (EMA) for gradual transitions

---

### ⏱️ DELAY (Echo Effect)

**What it does:**
- Creates echo/repeat of the sound
- Mix between dry (original) and wet (delayed) signal

**Settings:**
- Delay time: 0.3 seconds (fixed)
- Mix range: 0% - 70%

**Effect:**
- 0% → Dry signal only (no echo)
- 35% → Subtle echo
- 70% → Strong echo effect

---

## ⌨️ Keyboard Shortcuts

| Key | Action | Description |
|-----|--------|-------------|
| **SPACE** | Play/Pause | Toggle music playback |
| **R** | Reset | Reset all parameters to defaults |
| **H** | Help | Show/hide help text |
| **ESC** | Quit | Exit the application |

---

## 🎯 First-Time Walkthrough

**Complete beginner guide:**

```
STEP 1: Open terminal
STEP 2: cd vision-dj
STEP 3: source venv/bin/activate
        (you should see "(venv)" appear)
STEP 4: python -m src.vision_dj.main
STEP 5: Camera window opens
STEP 6: Show your hand to camera
        → Green skeleton appears on your hand
STEP 7: Raise hand up → Volume increases 🔊
STEP 8: Lower hand down → Volume decreases 🔉
STEP 9: Quick pinch gesture → Music starts ▶️
STEP 10: Spread fingers wide → Bright sound ✨
STEP 11: Pinch fingers together → Dark sound 🌑
STEP 12: Rotate wrist right → Echo appears 🔄
STEP 13: Experiment with combinations! 🎵
```

---

## 📊 Understanding the HUD

When the program runs, you'll see this overlay:

```
┌─────────────────────────────────┐
│ ▶️ PLAYING  (or ⏸️ PAUSED)      │
│                                 │
│ Volume:    0.75                 │
│ Cutoff:    5000 Hz              │
│ Delay Mix: 0.35                 │
└─────────────────────────────────┘

SPACE: Play/Pause  |  R: Reset  |  H: Hide Help  |  ESC: Quit
```

**Status indicators:**
- **▶️ PLAYING** (green) = Music is playing
- **⏸️ PAUSED** (orange) = Music is paused
- **Volume** = Current master volume (0.00 - 1.00)
- **Cutoff** = Low-pass filter frequency in Hz
- **Delay Mix** = Echo amount (0.00 - 0.70)

---

## 🐛 Troubleshooting

### ❌ "ModuleNotFoundError: No module named 'vision_dj'"

**Cause:** Running from wrong directory or wrong command

**Fix:**
```bash
# Make sure you're in vision-dj folder (project root)
cd vision-dj

# Activate venv
source venv/bin/activate

# Use the correct command
python -m src.vision_dj.main
```

---

### ❌ "FileNotFoundError: audio/track.wav not found"

**Cause:** Missing music file

**Fix:**
```bash
# Add a .wav file to the audio folder
cp your_song.wav audio/track.wav

# Or convert mp3 to wav (requires ffmpeg)
ffmpeg -i song.mp3 audio/track.wav

# Make sure the file is named exactly "track.wav"
ls audio/
# Should show: track.wav
```

---

### ❌ Camera window is black / "Camera not found"

**Cause:** Camera not accessible

**Fix:**
1. Close other apps using the camera (Zoom, Skype, etc.)
2. Grant camera permissions:
   - **Mac:** System Preferences → Security & Privacy → Camera
   - **Linux:** Check camera permissions
3. Try different camera index in `config.py`:
   ```python
   CAMERA_INDEX = 1  # or 2
   ```

---

### ❌ "Elinizi kameraya gosterin" (Show your hand to camera)

**Cause:** Hand not detected by MediaPipe

**Fix:**
- **Improve lighting** - Turn on lights, avoid backlighting
- **Move closer** - Get 1-2 feet from camera
- **Spread fingers** - Don't make a fist
- **Plain background** - Solid color helps detection
- **Clean palm** - Face palm toward camera
- Adjust confidence in `config.py`:
  ```python
  MP_MIN_DETECTION_CONFIDENCE = 0.5  # Lower = easier detection
  ```

---

### ❌ Hand detected but controls don't work

**Cause:** Gesture features not extracted properly

**Fix:**
- **Keep hand flat** - Don't bend fingers
- **Face palm forward** - Toward camera
- **Full hand visible** - Don't go outside frame
- **Move slowly** - Sudden movements confuse tracker
- Check that index finger tip is clearly visible

---

### ❌ Audio stutters or crackles

**Cause:** High CPU usage or audio buffer issues

**Fix:**
1. Close other applications
2. Increase audio block size in `config.py`:
   ```python
   AUDIO_BLOCK_SIZE = 1024  # From 512
   ```
3. Lower camera resolution:
   ```python
   CAMERA_WIDTH = 640
   CAMERA_HEIGHT = 480
   ```
4. Disable hand skeleton drawing (press `S` if implemented)

---

### ❌ Pinch gesture doesn't trigger play/pause

**Cause:** Pinch threshold too strict or timing issues

**Fix:**
1. Touch fingertips more firmly
2. Hold pinch for longer (0.5+ seconds)
3. Adjust threshold in `config.py`:
   ```python
   PINCH_THRESHOLD = 0.20  # Increase from 0.15
   ```
4. Use SPACE key as fallback

---

### ❌ Parameters change too fast/jittery

**Cause:** Not enough smoothing

**Fix:**
Increase smoothing in `config.py`:
```python
SMOOTHING_ALPHA = 0.1  # Lower = more smoothing
```

---

### ❌ Sample rate warning on audio load

**Warning message:**
```
⚠️  Uyarı: Sample rate 48000 → 44100 dönüşümü gerekli
```

**Cause:** Audio file has different sample rate

**Fix:**
1. Convert your audio file:
   ```bash
   ffmpeg -i input.wav -ar 44100 audio/track.wav
   ```
2. Or ignore - it will be resampled automatically

---

## ⚙️ Configuration (config.py)

Want to customize the experience? Edit `src/vision_dj/config.py`:

### Camera Settings
```python
CAMERA_INDEX = 0           # Change to 1 or 2 if issues
CAMERA_WIDTH = 1280        # Lower for better performance
CAMERA_HEIGHT = 720        # Lower for better performance
CAMERA_FPS = 30            # Frame rate
```

### MediaPipe Settings
```python
MP_MAX_NUM_HANDS = 1                   # Track 1 hand
MP_MIN_DETECTION_CONFIDENCE = 0.7      # Lower = easier detection
MP_MIN_TRACKING_CONFIDENCE = 0.5       # Lower = less strict
```

### Smoothing
```python
SMOOTHING_ALPHA = 0.3      # 0 = max smoothing, 1 = no smoothing
```

### Gesture Thresholds
```python
PINCH_THRESHOLD = 0.15         # Lower = easier to pinch
PINCH_DEBOUNCE_TIME = 0.5      # Seconds between pinch triggers
```

### Audio Effect Ranges
```python
VOLUME_MIN = 0.0
VOLUME_MAX = 1.0

CUTOFF_MIN = 100.0         # Hz (low end)
CUTOFF_MAX = 20000.0       # Hz (high end)

DELAY_TIME = 0.3           # Seconds
DELAY_MAX_MIX = 0.7        # Max wet mix (0-1)
```

### Audio Engine
```python
AUDIO_SAMPLE_RATE = 44100  # Hz
AUDIO_BLOCK_SIZE = 512     # Samples (lower = less latency)
AUDIO_FILE_PATH = "audio/track.wav"
```

---

## 🎓 Technical Details

### Architecture

```
┌─────────────┐
│   Camera    │ → Captures video frames
└──────┬──────┘
       ↓
┌─────────────┐
│   Vision    │ → MediaPipe hand tracking
│  (vision.py)│ → Extracts gesture features
└──────┬──────┘
       ↓
┌─────────────┐
│   Mapper    │ → Maps features to parameters
│ (mapper.py) │ → Smoothing (EMA)
└──────┬──────┘
       ↓
┌─────────────┐
│AudioEngine  │ → Real-time DSP
│(audio_      │ → Low-pass filter
│ engine.py)  │ → Delay effect
└─────────────┘
```

### Gesture Features Extracted

1. **Pinch Ratio** (thumb-index distance)
   - Normalized to 0..1
   - 0 = fingers touching, 1 = fully spread

2. **Index Tip Y (Inverted)** (finger height)
   - Normalized to 0..1
   - 0 = bottom of frame, 1 = top of frame

3. **Wrist Yaw** (wrist rotation)
   - Calculated from wrist→middle-finger vector
   - Normalized to 0..1
   - 0 = rotated left, 1 = rotated right

### DSP Pipeline

```
Input Audio
    ↓
[Low-Pass Filter] ← Cutoff frequency
    ↓
[Delay Effect]    ← Delay mix
    ↓
[Volume]          ← Master volume
    ↓
Output Audio
```

**Low-Pass Filter:**
- Simple one-pole IIR filter
- Formula: `y[n] = α·x[n] + (1-α)·y[n-1]`
- α depends on cutoff frequency

**Delay:**
- Circular buffer (0.3 seconds)
- Mix between dry and delayed signal
- No feedback (single repeat)

---

## 💡 Pro Tips

1. **Start simple** - Try one control at a time
2. **Good lighting** - Makes huge difference in tracking
3. **Smooth movements** - Slow, deliberate gestures work best
4. **Practice pinch** - Get comfortable with pinch gesture first
5. **Use keyboard** - SPACE for play/pause if gesture fails
6. **Experiment** - Try combining volume + filter for dynamic effects
7. **Plain background** - Solid wall behind you helps tracking
8. **Clean audio** - Use high-quality .wav files (44.1 kHz, stereo)

---

## 🎵 Creative Use Cases

### DJ Performance
- **Volume fades** - Smooth transitions between tracks
- **Filter sweeps** - Classic DJ move (open/close filter)
- **Echo throws** - Add delay on specific moments

### Music Production
- **Live mixing** - Real-time effect control during recording
- **Performance** - Add gestural control to live sets
- **Experimentation** - Discover new sounds through hand movements

### Learning
- **Understand filters** - See how cutoff affects sound
- **DSP basics** - Learn delay, volume, filtering concepts
- **Computer vision** - Explore MediaPipe hand tracking

---

## 🚀 Next Time You Want to Use It

**Quick reminder:**

```bash
# 1. Open terminal
# 2. Navigate and activate
cd vision-dj
source venv/bin/activate

# 3. Run (remember this command!)
python -m src.vision_dj.main

# 4. Show hand to camera
# 5. Raise hand = volume up
# 6. Quick pinch = play music
# 7. Enjoy! 🎵
```

---

## 📋 Requirements

**Python Packages** (from requirements.txt):
```
opencv-python>=4.8.0
mediapipe>=0.10.0
sounddevice>=0.4.6
soundfile>=0.12.1
numpy>=1.24.0
```

**System Requirements:**
- Python 3.8+
- Webcam
- Audio output device
- Good lighting
- 4GB+ RAM recommended

**Supported Platforms:**
- ✅ macOS
- ✅ Linux
- ✅ Windows

---

## 🤝 Contributing

Want to improve Vision-DJ?

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

**Ideas for contributions:**
- Add more effects (reverb, distortion)
- Two-hand control
- Recording feature
- Preset system
- MIDI output
- Better UI/visualization

---

## 📄 License

MIT License - Free to use and modify!

---

## 👤 Author

**Furkan Emre Guler**
- GitHub: [@furkanemreguler](https://github.com/furkanemreguler)

---

## 🎵 Happy DJ-ing!

**Remember:** The magic command to start is:
```bash
python -m src.vision_dj.main
```

**Made with ❤️ and ✋**

*Control music with your hands in the air!*

---

## 🏆 Acknowledgements

- [MediaPipe](https://google.github.io/mediapipe/) - Amazing hand tracking
- [OpenCV](https://opencv.org/) - Computer vision library
- [sounddevice](https://python-sounddevice.readthedocs.io/) - Audio playback
- [soundfile](https://python-soundfile.readthedocs.io/) - Audio file I/O
- Vision-DJ community 🙌