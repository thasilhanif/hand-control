# Hand Gesture Game Controller

A Python learning project that experiments with using webcam hand gestures as keyboard inputs for a racing game.

## Features

- MediaPipe hand tracking and visual feedback.
- One-hand or two-hand steering gestures.
- Sends A/D keyboard events based on the detected direction.

## Getting started

Use Python, a webcam, and a desktop environment with GUI support. From the repository directory:

```bash
python -m pip install opencv-python numpy "mediapipe==0.10.21" pynput
python "game.py"
```

## Usage

Use a local, non-sensitive game window where A/D are steering controls. The program sends real keyboard events, so avoid keeping unrelated apps focused. Press q to exit.

## Project status

Experimental controller, not intended for real vehicles or safety-critical use. Webcam, OS keyboard permissions, and legacy MediaPipe Hands support are required.
