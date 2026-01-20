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

# Ensure you have the required images in the project directory:
# - blank.jpg (displayed when mouth is closed)
# - mouth.jpg (displayed when mouth is open)
# - actually-cat.jpg (displayed when pointing gesture detected)
# - happy-cat.jpg (displayed when both hands are up)

# Run the application with default camera (ID 1)
python meme_detector.py

# Or specify a different camera ID
python meme_detector.py --camera-id 0
```

## Requirements

- **Python 3.7+** (tested with Python 3.8+)
- **Camera access** (webcam or built-in camera)
- **Required images**: `blank.jpg`, `mouth.jpg`, `actually-cat.jpg`, and `happy-cat.jpg` in the project directory

### Dependencies
- `opencv-python==4.8.1.78` - Computer vision and camera handling
- `mediapipe==0.10.8` - Facial landmark detection
- `numpy==1.24.3` - Numerical computations

## Usage

1. **Start the application**:
   ```bash
   python meme_detector.py                    # Uses default camera (ID 1)
   python meme_detector.py --camera-id 0     # Use built-in camera (ID 0)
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

1. **Camera Capture**: Captures video frames from your webcam and flips them horizontally for mirror effect
2. **Face Detection**: MediaPipe detects facial landmarks using face mesh detection with up to 1 face
3. **Hand Detection**: Dual-hand tracking for gesture recognition
4. **Gesture Detection**: Analyzes:
   - **Mouth state**: Calculates mouth opening using vertical distance between upper lip (landmark 13) and lower lip (landmark 18), threshold of 30.0 pixels
   - **Tongue detection**: Detects if tongue tip (landmark 14) extends at least 5 pixels below lower lip
   - **Pointing gesture**: Checks if index finger is extended and highest compared to other fingers (with 3% tolerance and 0.015 margin)
   - **Both hands up**: Detects when both hands are raised with middle finger tips above 0.4 of frame height
5. **History-based smoothing**: Uses majority voting from 3-5 frame history for stable detection
6. **Priority-based selection**: Chooses which meme to display based on gesture priority
7. **Meme Display**: Shows appropriate image (400x400) with live status indicators and frame count logging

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
- Application will print warnings if images fail to load

**Detection too sensitive/not sensitive:**
- Edit `meme_detector.py`: adjust `mouth_open_threshold` value (currently 30.0)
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
├── meme_detector.py        # Main application with MemeDetector class
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .git/                  # Git repository
├── blank.jpg              # Meme for closed mouth
├── mouth.jpg              # Meme for open mouth
├── actually-cat.jpg       # Meme for pointing gesture
└── happy-cat.jpg          # Meme for both hands up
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

