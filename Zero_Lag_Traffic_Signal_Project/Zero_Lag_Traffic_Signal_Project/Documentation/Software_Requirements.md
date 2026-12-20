# Software Requirements

## Operating system

Windows 10 or 11 (the installation steps are written for Windows).

## Python

- Python 3.10, 3.11 or 3.12.

## Python packages (`requirements.txt`)

| Package | Use |
|---------|-----|
| ultralytics | YOLOv8 model and inference (installs PyTorch) |
| opencv-python | Webcam capture, drawing, display |
| numpy | Array handling for frames (used by OpenCV and YOLO) |
| pyserial | USB serial communication with the Arduino |
| pytest | Unit tests (development only) |

## Arduino

- Arduino IDE 2.x.
- Board package for the Arduino Uno (installed through the IDE's Boards Manager).

## Model

- `yolov8n.pt` (pretrained COCO weights). Downloaded automatically by Ultralytics on first run
  or placed manually in the project root.
