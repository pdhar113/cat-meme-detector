# Meme Detector with MediaPipe

A Python application that uses MediaPipe to detect facial expressions and display memes based on mouth state in real-time.

## Features

- **Real-time camera processing** - Live video feed analysis
- **Facial landmark detection** - Uses MediaPipe face mesh for accurate mouth detection
- **Tongue detection** - Detects when tongue is sticking out
- **Pointing gesture detection** - Recognizes finger pointing up gesture
- **Both hands up detection** - Detects when both hands are raised
- **Dual window display** - Camera feed + meme display
- **Multiple memes** - Displays different memes based on detected gestures
- **Smooth transitions** - History-based smoothing for stable detection

## Quick Start

### Install and run
```bash
# Clone or download the project
git clone <repository-url>
cd cat-main

# Install dependencies
pip install -r requirements.txt

# Run the application with default camera (ID 1)
python main.py

# Or specify a different camera ID
python main.py --camera-id 0
```

## Requirements

### System Requirements
- **Python 3.7+** (tested with Python 3.11+)
- **Camera**: Webcam or built-in camera access
- **OS**: Windows, macOS, or Linux
- **RAM**: Minimum 2GB (4GB+ recommended for smooth performance)

### Python Dependencies
All dependencies are listed in `requirements.txt`:

```
mediapipe==0.10.8      # Facial and hand landmark detection
opencv-python==4.8.1.78  # Computer vision and camera handling
numpy==1.24.3          # Numerical computations
```

**Install all dependencies:**
```bash
pip install -r requirements.txt
```

**Or install individually:**
```bash
pip install mediapipe==0.10.8 opencv-python==4.8.1.78 numpy==1.24.3
```

### File Requirements
- **images/** folder containing 4 meme images:
  - `blank.jpg` - Displayed when mouth is closed
  - `mouth.jpg` - Displayed when mouth is open
  - `actually-cat.jpg` - Displayed when pointing gesture detected
  - `happy-cat.jpg` - Displayed when both hands are up

## Usage

1. **Start the application**:
   ```bash
   python main.py                    # Uses default camera (ID 1)
   python main.py --camera-id 0     # Use built-in camera (ID 0)
   ```

2. **Window display**:
   - **Camera Feed**: Shows your live camera with real-time status indicators
   - **Meme Display**: Shows the appropriate meme based on your gestures (400x400 window)

3. **Gestures** (in priority order):
   - **Both hands up** ✋✋ → Shows `happy-cat.jpg` (with "HAPPY CAT meme" status)
   - **Pointing up** ☝ → Shows `actually-cat.jpg` (with "CAT meme" status)
   - **Mouth open + Tongue out** 👅 → Shows `mouth.jpg` (Tongue detected!)
   - **Mouth open** 😮 → Shows `mouth.jpg`
   - **Mouth closed** 😐 → Shows `blank.jpg`

4. **Controls**:
   - Press `q` to quit the application
   - Make sure your face is visible in the camera
   - Perform gestures to see different memes
   - Real-time detection with frame-by-frame feedback in console every 30 frames

## How it Works

1. **Camera Capture** - Captures and mirrors video frames for natural display
2. **Face Detection** - `FaceDetector` analyzes mouth state and tongue position
3. **Hand Detection** - `HandDetector` recognizes pointing and hands-up gestures  
4. **Gesture Analysis** - Evaluates multiple inputs with history-based smoothing
5. **Meme Selection** - `MemeManager` prioritizes and displays appropriate image
6. **Real-time Display** - Shows camera feed + meme with status indicators

### Detection Details

- **Mouth**: Vertical distance between lips > 30 pixels = open
- **Tongue**: Extends ≥5 pixels below lower lip  
- **Pointing**: Index finger extended and highest (3% tolerance)
- **Both hands**: Middle fingers above 0.4 frame height
- **Smoothing**: Majority voting from 3-5 frame history for stability

## Troubleshooting

### Common Issues

**Camera not working:**
- Make sure no other applications are using the camera
- Check camera permissions in your system settings
- Try restarting the application

**Dependencies not installing:**
```bash
# Update pip first
pip install --upgrade pip

# Install with specific versions
pip install opencv-python==4.8.1.78 mediapipe==0.10.8 numpy==1.24.3
```

**Images not displaying:**
- Verify all 4 images are in the project directory: `blank.jpg`, `mouth.jpg`, `actually-cat.jpg`, `happy-cat.jpg`
- Check file permissions and image formats (JPG/JPEG)
- Applicface_detector.py`: adjust `mouth_open_threshold` (currently 30.0)
- Edit `hand_detector.py`: adjust thresholds and margins for pointing/hands-up detection
- Lower mouth threshold = more sensitive to open mouth
- Adjust `margin` (currently 0.015) and `extension_ok` (currently 1.03) for pointing
- Lower value = more sensitive, higher value = less sensitive
- For pointing detection: adjust `extension_ok` tolerance (currently 1.03 = 3% more extended) and `margin` (currently 0.015)
- For hands up detection: adjust hand height threshold (currently 0.4) and vertical margin (currently 0.1)

**Python version issues:**
- Ensure Python 3.7+ is installed
- Try using `python3` instead of `python`

## Platform-Specific Notes

**macOS:**
- May need to grant camera permissions in System Preferences
- If using Homebrew Python, ensure it's in your PATH

**Windows:**
- Make sure Visual C++ Redistributable is installed
- Use `python` command instead of `python3`

**Linux:**
- Install additional packages: `sudo apt-get install python3-opencv`
- Ensure camera permissions are granted

## Project Structure

```
cat-main/
├── main.py                 # Entry point - runs MemeDetectorApp
├── face_detector.py        # FaceDetector class - mouth/tongue detection
├── hand_detector.py        # HandDetector class - gesture recognition
├── meme_manager.py         # MemeManager class - image loading & selection
├── images/                 # Meme images folder
│   ├── blank.jpg          # Displayed when mouth closed
│   ├── mouth.jpg          # Displayed when mouth open
│   ├── actually-cat.jpg   # Displayed when pointing detected
│   └── happy-cat.jpg      # Displayed when both hands up
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── .git/                  # Git repository
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request


## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Install dependencies with `pip install -r requirements.txt`
3. Open an issue with your system details and error messages

