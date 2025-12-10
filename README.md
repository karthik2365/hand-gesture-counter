# 🖐️ Hand Gesture Number Recognition

A Python application that uses your webcam to detect hand gestures and recognize which number (0-10) you're showing with your fingers.

## Features

- **Real-time hand detection** using MediaPipe
- **Finger counting** for numbers 0-5 per hand (0-10 with both hands)
- **Mirror display** for intuitive interaction
- **FPS counter** to monitor performance
- **Support for both hands** - can count up to 10 fingers!
- **Visual feedback** with hand landmark visualization

## Requirements

- Python 3.8+
- Webcam

## Installation

1. **Navigate to the project directory:**
   ```bash
   cd hand-gesture-counter
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Mac/Linux
   # or
   .\venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the main script:

```bash
python main.py
```

### Controls

- **Show your hand** to the camera
- **Extend fingers** to show numbers 1-5
- **Close fist** for 0
- **Use both hands** to show numbers 6-10
- Press **'Q'** to quit

## How It Works

1. **MediaPipe Hands** detects and tracks hand landmarks in real-time
2. The program identifies **21 key points** on each hand
3. **Finger detection** is based on:
   - **Thumb**: Horizontal position relative to palm
   - **Other fingers**: Vertical position of fingertip relative to knuckle
4. The count is displayed on screen with visual feedback

## Hand Landmarks

```
    8   12  16  20
    |   |   |   |
    7   11  15  19
    |   |   |   |
    6   10  14  18
    |   |   |   |
    5---9---13--17
         \  |  /
          \ | /
           \|/
        4---3---2---1---0 (wrist)
```

## Troubleshooting

- **Camera not detected**: Make sure no other application is using the camera
- **Low FPS**: Try reducing the camera resolution or closing other applications
- **Inaccurate detection**: Ensure good lighting and keep your hand clearly visible

## License

MIT License
