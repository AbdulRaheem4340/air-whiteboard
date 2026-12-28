# Air Whiteboard (Version 4)

A **touchless, privacy-first virtual whiteboard** controlled with hand gestures in mid-air using only a normal laptop webcam.

Write in the air with your index finger, erase strokes, pan the canvas, change colors, undo/redo, and save your board — **without your face or webcam video ever appearing on screen**. Only the clean whiteboard canvas is displayed.

---

## ✨ Features

- **Touchless hand tracking** powered by **Google MediaPipe Hand Landmarker** (pre-trained model, **21 hand landmarks**, **up to 4 hands**, real-time `LIVE_STREAM` mode).
- **Privacy-first display** — the webcam runs in the background for tracking only; the window renders **only the whiteboard canvas**, toolbar, and status bar (no face / camera feed).
- **Pen, Eraser, and Pan tools** with multiple colors, brush-size control, rainbow color option, and light/dark palette toggle.
- **Large virtual canvas** — drawing is stored on a canvas larger than the visible window, so panning and zooming never lose your work.
- **Undo & Redo** (`z` / `y`, up to 25 steps) and **Clear** (`c`) — even Clear can be undone.
- **Smooth drawing** — fingertip coordinates are smoothed with moving averages (`numpy`) to reduce camera jitter, and accidental stroke jumps are prevented.
- **Grid overlay** (`g`) and **Save to PNG** (`s`).
- **Keyboard & mouse fallback** — every tool and toolbar button can also be selected with keyboard shortcuts or mouse clicks.
- **Offline after first run** — `hand_landmarker.task` is stored locally; internet is only needed the first time to download the model and install Python packages.

---

## 🛠️ Libraries Used

| Library | Role in this project |
|---|---|
| **Google MediaPipe** (`mediapipe`) | Pre-trained `hand_landmarker.task` model that detects hands and returns 21 `(x, y, z)` landmarks in real time. **No custom dataset or model training was used.** |
| **OpenCV** (`cv2`) | Open-source computer vision library for webcam capture (`cv2.VideoCapture`), BGR↔RGB conversion, drawing lines/circles/UI (`cv2.line`, `cv2.circle`, `cv2.putText`), zoom (`cv2.resize`), display, mouse/keyboard input, and saving PNGs (`cv2.imwrite`). |
| **NumPy** (`numpy`) | Fast array math for creating the canvas, smoothing fingertip positions (`np.mean`), distance checks (`np.hypot`), and clamping zoom/pan limits (`np.clip`). |
| **Protobuf** (`google.protobuf`) | Required dependency for MediaPipe Tasks runtime. |
| **Python standard library** | `threading.Lock` (safe sharing of hand results between MediaPipe's background thread and the main drawing thread), `collections.deque` (bounded undo/redo stacks), `time` (timestamps/cooldowns), `urllib.request` (one-time model download). |

---

## 📦 Installation

Requires **Python 3.10+** and a working webcam.

```bash
python -m pip install --upgrade mediapipe protobuf opencv-python numpy
```

---

## ▶️ How to Run

From the project folder, run:

```bash
python air_whiteboard_v4.py
```

> **First run:** If `hand_landmarker.task` is not present in the folder, the script automatically downloads it (~7.5 MB) from Google's official MediaPipe storage URL into the current directory. After that, subsequent runs work offline.
>
> Make sure you run the command from this repository's root folder so the model is saved and found in the right place.

---

## ✋ Hand Gestures

| Gesture | Action |
|---|---|
| **Index finger up only** | Draw, erase, or hover/select toolbar buttons and color swatches |
| **Open palm (all fingers up)** | Pan (move) the whole whiteboard canvas |
| **Closed fist (all fingers down)** | Idle / stop — nothing is drawn |

> **Note on gesture zoom:** Two-finger gesture zoom is disabled by default (`GESTURE_ZOOM_ENABLED = False`) to avoid accidental zooming while writing. Use `+`, `-`, and `0` on the keyboard for zoom instead (or set that flag to `True` in `air_whiteboard_v4.py` to re-enable two-finger zoom).

---

## ⌨️ Keyboard & Mouse Controls

| Key | Action |
|---|---|
| `1` | Select **Pencil / Draw** |
| `2` | Select **Eraser** |
| `3` | Select **Pan** tool |
| `z` | **Undo** last stroke / action (up to 25 steps, also undoes Clear) |
| `y` | **Redo** |
| `c` | **Clear** the whiteboard |
| `s` | **Save** the canvas as a PNG image |
| `g` | Toggle **grid** overlay |
| `d` | Toggle **light / dark UI mode** |
| `[` / `]` | Decrease / increase **brush size** |
| `+` (`=`) / `-` | **Zoom in** / **zoom out** |
| `0` | **Reset view** (zoom 1×, centered pan) |
| `q` | **Quit** the application |
| **Mouse** | Click any toolbar button, color swatch, or slider directly |

---

## ⚙️ How It Works

1. OpenCV captures a webcam frame and mirrors it horizontally so moving your hand right moves the cursor right.
2. The frame is converted from **BGR to RGB** and passed to MediaPipe `HandLandmarker.detect_async()` in `LIVE_STREAM` mode.
3. MediaPipe returns normalized **21 hand landmarks** (wrist + joints of thumb, index, middle, ring, and little finger).
4. The app scales landmarks to pixel coordinates, smooths the fingertip position, and applies simple finger-state rules (e.g., fingertip higher than lower joint = finger up) to recognize gestures.
5. Strokes are drawn onto a persistent virtual canvas with OpenCV. The program displays **only that canvas** (never the camera frame), with the toolbar and status bar drawn on top.

---

## 📁 Repository Contents

- `air_whiteboard_v4.py` — complete standalone application (v4).
- `README.md` — this documentation.

*(The pre-trained model file `hand_landmarker.task` is intentionally not committed; it is downloaded automatically on first run.)*
