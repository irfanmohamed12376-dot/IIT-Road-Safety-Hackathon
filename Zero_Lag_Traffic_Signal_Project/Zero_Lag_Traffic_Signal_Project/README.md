# ZERO LAG - AI-Based Smart Traffic Signal Management System

An intelligent traffic signal prototype that uses a laptop webcam, a pretrained
YOLOv8 model and an Arduino Uno to adjust green-signal duration according to
the number of vehicles detected.

> **Status:** Working software and firmware with unit tests for the logic modules.
> Hardware integration and real-world accuracy have **not** been validated yet.
> See [Testing and Results](Documentation/Testing_and_Results.md).

## Overview

A laptop webcam captures live traffic. OpenCV handles the frames, YOLOv8 detects
cars, motorcycles, buses and trucks, and the application counts them and classifies
the traffic as Low, Medium or High. The Python program then sends `RED` or `GREEN`
commands over USB serial to an Arduino Uno, which drives a red and a green LED.
Green time follows the density class.

## Objectives

- Demonstrate adaptive signal timing based on detected vehicle count.
- Keep the system low-cost and built from accessible parts.
- Provide a clear, documented Python-Arduino serial protocol.
- Lay groundwork for future rider and pedestrian safety features.

## Features (implemented)

- Live webcam capture and monitoring window
- YOLOv8 vehicle detection with bounding boxes, labels and confidence
- Vehicle counting over four COCO vehicle classes with confidence filtering
- Median smoothing of the count over the last 5 frames
- Configurable Low / Medium / High density thresholds
- Adaptive green timing: 5 s / 8 s / 12 s, with 3 s red
- USB serial communication with PING/PONG handshake and reconnection
- Arduino firmware with input validation, a watchdog and a safe start in red
- Graceful shutdown: signal goes to red, camera and port are released

## Not implemented

- Direct pedestrian detection
- Dedicated two-wheeler (rider) detection or classification
- Unique vehicle tracking across frames
- Yellow signal phase, emergency-vehicle priority, multi-junction coordination

## Technologies

Python 3.10-3.12 · OpenCV · Ultralytics YOLOv8 · NumPy · PySerial · Arduino C/C++ (Arduino IDE)

## Hardware requirements

| Item | Quantity | Notes |
|------|----------|-------|
| Laptop with webcam | 1 | Built-in or external USB webcam |
| Arduino Uno | 1 | Connected by USB |
| Red LED | 1 | Connected to pin D8 |
| Green LED | 1 | Connected to pin D9 |
| 220 ohm resistors | 2 | One per LED |
| Jumper wires | several | |
| USB cable (type B for Uno) | 1 | Serial link to the laptop |

See [Hardware Requirements](Documentation/Hardware_Requirements.md) and `Diagrams/Circuit_Diagram.png`.

## Software requirements

- Windows 10/11 (instructions below are for Windows)
- Python 3.10, 3.11 or 3.12
- Arduino IDE 2.x
- Dependencies in `requirements.txt`

## Architecture

```
Webcam -> OpenCV -> YOLOv8 -> Vehicle counting -> Density classification
      -> Signal controller (timing) -> PySerial -> Arduino Uno -> Red / Green LEDs
```

See `Diagrams/System_Block_Diagram.png` and [System Architecture](Documentation/System_Architecture.md).

## Working principle

1. Start: open webcam, load YOLOv8, connect to Arduino, start in RED.
2. Each frame: detect vehicles and count them (smoothed over 5 frames).
3. Classify density: 0-3 Low, 4-7 Medium, 8+ High.
4. When RED ends (3 s), choose GREEN duration from the current density: 5 / 8 / 12 s.
5. Send `GREEN`, wait, then send `RED`, and repeat.

See [Working Principle](Documentation/Working_Principle.md) and `Diagrams/System_Flowchart.png`.

## Folder structure

```
Zero_Lag_Traffic_Signal_Project/
├── Source_Code/          Python application modules
├── Arduino_Code/         traffic_signal.ino (Arduino Uno firmware)
├── AI_Model/             Model notes (weights are not included)
├── Documentation/        Technical documents
├── Diagrams/             Block diagram, flowchart, circuit diagram
├── Screenshots/          Placeholder for real screenshots
├── Demo/                 Placeholder for demo video
├── Tests/                Unit tests (no hardware needed)
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Installation (Windows)

1. Install **Python 3.10-3.12** from python.org. Tick *Add Python to PATH*.
2. Install **Arduino IDE 2.x** from arduino.cc.
3. Open `Arduino_Code/traffic_signal.ino` in the Arduino IDE.
4. Select **Tools > Board > Arduino Uno**.
5. Connect the Uno by USB and select its COM port under **Tools > Port** (for example COM3).
6. Click **Upload**. Close the Arduino IDE's Serial Monitor before running Python, since only one program can use the port.
7. Open the project folder in VS Code (or a terminal).
8. Create and activate a virtual environment (recommended):

   ```bat
   python -m venv .venv
   .venv\Scripts\activate
   ```

9. Install dependencies:

   ```bat
   pip install -r requirements.txt
   ```

10. Set `SERIAL_PORT` in `Source_Code/config.py` to the COM port from step 5.

## Configuration

All settings are in `Source_Code/config.py`:

| Setting | Purpose | Default |
|---------|---------|---------|
| `CAMERA_INDEX` | Webcam index | 0 |
| `MODEL_PATH` | YOLO weights | `yolov8n.pt` |
| `CONFIDENCE_THRESHOLD` | Minimum detection confidence | 0.40 |
| `LOW_MAX_VEHICLES`, `MEDIUM_MAX_VEHICLES` | Density thresholds | 3, 7 |
| `RED_DURATION_S` | Red phase | 3 |
| `GREEN_DURATION_S` | Green by density | 5 / 8 / 12 |
| `SERIAL_PORT`, `SERIAL_BAUD_RATE` | Arduino link | COM3, 9600 |

## Execution

Run the program from the project root:

```bat
python Source_Code\main.py
```

Press **q** in the monitor window to quit.

Run the unit tests (no webcam, model or Arduino needed):

```bat
pip install pytest
python -m pytest Tests -v
```

## Serial protocol

| Python sends | Arduino replies | Meaning |
|--------------|-----------------|---------|
| `PING` | `PONG` | Connection check |
| `RED` | `OK RED` | Red on, green off |
| `GREEN` | `OK GREEN` | Green on, red off |
| other text | `ERR UNKNOWN_COMMAND` | Rejected |

See [Python-Arduino Serial Communication](Documentation/Working_Principle.md#python-arduino-serial-communication).

## Troubleshooting

| Problem | What to check |
|---------|---------------|
| `Could not open webcam at index 0` | Close other apps using the camera; try `CAMERA_INDEX = 1` |
| Model fails to load or download | Check internet access; or place `yolov8n.pt` in the project root |
| `Could not open COM3` | Wrong port; Arduino IDE Serial Monitor still open; cable is data-capable |
| `No PONG from Arduino` | Sketch not uploaded; wrong baud rate (must be 9600) |
| LEDs do not change | Check wiring to D8/D9 and GND; LED polarity; resistors fitted |
| Count is unstable | Improve lighting; raise `CONFIDENCE_THRESHOLD`; raise `COUNT_WINDOW_SIZE` |
| `Monitor-only mode` message | Arduino not connected; the vision part still runs |

## Limitations

- Per-frame counting with median smoothing; no vehicle tracking, so repeated vehicles can be counted in successive frames when the window is short.
- Uses a generic COCO model; accuracy on local traffic is unknown.
- Counts all vehicles in view; does not distinguish lanes or directions.
- Fixed phase timing; no yellow phase; not a certified traffic controller.
- Not tested on real roads.

## Future scope

Dedicated two-wheeler detection, pedestrian detection and protected crossing phases,
emergency vehicle prioritization, multi-intersection coordination, a yellow phase with
safety interlocks, and real-world testing and validation.

## Team

- Mohamed Irfan
- Hariharan T C
- Jenalton V
- Jeevan C

Chennai Institute of Technology, Tamil Nadu, India.

## Licence

MIT. See `LICENSE`.
