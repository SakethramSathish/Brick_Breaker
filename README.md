# 🎮 T A M Brick Breaker

A hand-tracked Brick Breaker game built with Python using MediaPipe, OpenCV, and Pygame.

The paddle is controlled by your hand position in front of the webcam. Break the custom `T A M` brick pattern while avoiding misses and preserving lives.

---

## 🚀 Features

- Webcam-based hand tracking using `mediapipe`
- Paddle movement driven by finger position
- Smooth brick-breaking gameplay with custom `T A M` letter layout
- Lives display and game over / restart support
- Fullscreen Pygame experience

---

## 🧩 Requirements

- Python 3.8+
- `pygame`
- `opencv-python`
- `mediapipe`

---

## ⚙️ Installation

```bash
python -m pip install pygame opencv-python mediapipe
```

---

## ▶️ Run the game

```bash
python app.py
```

Use your hand in front of the webcam to move the paddle left and right.

Press `Q` or `ESC` to quit anytime.

When the game ends, press `R` to restart or `Q`/`ESC` to exit.

---

## 🕹️ Controls

- Move paddle: hand position in webcam view
- Quit: `Q` or `ESC`
- Restart after game over: `R`

---

## 📁 Project Structure

- `app.py` — main game and hand-tracking implementation

---

## 💡 Notes

- A webcam is required for hand tracking.
- If the camera feed is not detected, the game will exit.

Enjoy the game! 🧱✨
