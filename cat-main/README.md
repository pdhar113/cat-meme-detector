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
cd meme-detector

# Install dependencies
pip install -r requirements.txt

# Ensure you have the required images in the project directory:
# - blank.jpg (displayed when mouth is closed)
# - mouth.jpg (displayed when mouth is open)
# - actually-cat.jpg (displayed when pointing gesture detected)
# - happy-cat.jpg (displayed when both hands are up)

# Run the application
python meme_detector.py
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
   - **Camera Feed**: Shows your live camera with status indicators
   - **Meme Display**: Shows the appropriate meme based on your gestures

3. **Gestures** (in priority order):
   - **Both hands up** ✋✋ → Shows `happy-cat.jpg`
   - **Pointing up** ☝ → Shows `actually-cat.jpg`
   - **Mouth open + Tongue out** 👅 → Shows `mouth.jpg`
   - **Mouth open** 😮 → Shows `mouth.jpg`
   - **Mouth closed** 😐 → Shows `blank.jpg`

4. **Controls**:
   - Press `q` to quit the application
   - Make sure your face is visible in the camera
   - Perform gestures to see different memes

## How it Works

1. **Camera Capture**: Captures video frames from your webcam
2. **Face Detection**: MediaPipe detects facial landmarks in real-time
3. **Gesture Detection**: Analyzes:
   - **Mouth state**: Calculates mouth opening using facial landmarks
   - **Tongue detection**: Detects if tongue tip extends below lower lip
   - **Pointing gesture**: Checks if index finger is extended and highest
   - **Both hands up**: Detects when both hands are raised above frame center
4. **Priority-based selection**: Chooses which meme to display based on detected gestures
5. **Meme Display**: Shows appropriate image with live status indicators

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
- Adjust gesture detection margins (e.g., `extension_ok`, `margin` for pointing detection)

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
meme-detector/
├── meme_detector.py      # Main application
├── requirements.txt      # Python dependencies
├── README.md             # This file
├── blank.jpg             # Meme for closed mouth
├── mouth.jpg             # Meme for open mouth
├── actually-cat.jpg      # Meme for pointing gesture
└── happy-cat.jpg         # Meme for both hands up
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

