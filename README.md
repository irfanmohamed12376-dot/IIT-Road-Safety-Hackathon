<div align="center">

# ZERO LAG
### AI-Based Smart Traffic Signal Management System

*Smarter signals. Safer roads.*

![Python](https://img.shields.io/badge/Python-3.10%E2%80%953.12-blue?logo=python&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Model-YOLOv8-00FFFF)
![OpenCV](https://img.shields.io/badge/Vision-OpenCV-5C3EE8?logo=opencv&logoColor=white)
![Arduino](https://img.shields.io/badge/Hardware-Arduino%20Uno-00979D?logo=arduino&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Prototype-orange)

A low-cost prototype that makes traffic signal timing respond to the vehicles actually
waiting at a junction. A laptop webcam and a YOLOv8 model count vehicles, and an Arduino
Uno switches the signal lights according to the traffic density.

[Overview](#overview) · [How it works](#how-it-works) · [Quick start](#quick-start) · [Documentation](#documentation) · [Team](#team)

</div>

> **Project status:** The software and firmware are complete, and the logic modules have unit
> tests. Hardware integration, detection accuracy and road-safety impact have **not** yet been
> measured or validated. This is a demonstration prototype, not a deployed traffic controller.

---

## Overview

Most traffic signals run fixed cycles. Every approach gets the same green time whether it is
empty or queued, so green time is often wasted and busy approaches can clear too slowly.
Unnecessary waiting and unpredictable queues increase risk for everyone at the junction,
especially two-wheeler riders and pedestrians.

ZERO LAG explores a simple alternative:

1. **See** the approach with a webcam.
2. **Count** the vehicles with a pretrained YOLOv8 model.
3. **Classify** the traffic as Low, Medium or High.
4. **Adapt** the green time: 5 s, 8 s or 12 s, with a fixed 3 s red.
5. **Signal** through an Arduino Uno that drives the red and green LEDs.

### Key features

- 🎥 **Live monitoring** with bounding boxes, labels and confidence scores
- 🚗 **Vehicle counting** for cars, motorcycles, buses and trucks, with confidence filtering
- 📊 **Stable counts** from a median over the last five frames
- 🚦 **Adaptive timing** with configurable density thresholds and green durations
- 🔌 **USB serial control** with a documented protocol, handshake and automatic reconnection
- 🛡️ **Fail-safe firmware:** starts in red, never lights both LEDs, and returns to red if commands stop
- 🧪 **Unit tests** for the density, counting, controller and protocol logic, runnable without hardware
- 📚 **Full documentation** with block diagram, flowchart and circuit diagram

### What it does not do (yet)

- Detect pedestrians or dedicated two-wheeler riders
- Track individual vehicles across frames
- Include a yellow phase, emergency-vehicle priority or multi-junction coordination

---

## How it works

![System block diagram](Diagrams/System_Block_Diagram.png)

```
Webcam → OpenCV → YOLOv8 → Vehicle counting → Density classification
       → Signal controller → USB serial → Arduino Uno → Red / Green LEDs
```

| Vehicle count | Density | Green time |
|:-------------:|:-------:|:----------:|
| 0 – 3         | Low     | 5 s        |
| 4 – 7         | Medium  | 8 s        |
| 8 or more     | High    | 12 s       |

Red is always 3 seconds. The green duration is chosen at the start of each green phase,
using the density at that moment.

See the [flowchart](Diagrams/System_Flowchart.png) and the
[working principle](Documentation/Working_Principle.md) for the full cycle.

---

## Hardware

| Component | Qty | Connection |
|-----------|:---:|------------|
| Laptop with webcam | 1 | Runs the Python application |
| Arduino Uno | 1 | USB to the laptop |
| Red LED | 1 | Pin **D8** through a 220 Ω resistor, cathode to GND |
| Green LED | 1 | Pin **D9** through a 220 Ω resistor, cathode to GND |
| 220 Ω resistors | 2 | One per LED |
| Jumper wires, USB cable | — | — |

![Circuit diagram](Diagrams/Circuit_Diagram.png)

Only the parts above are used. The project does not use an ESP32, Raspberry Pi, servo or yellow LED.

---

## Quick start

These steps are written for **Windows**. You need Python 3.10–3.12, the Arduino IDE 2.x and the
Arduino Uno connected by USB.

**1. Flash the Arduino**

1. Open `Arduino_Code/traffic_signal.ino` in the Arduino IDE.
2. Select **Tools → Board → Arduino Uno** and the correct **Tools → Port**.
3. Click **Upload**, then close the Serial Monitor.

**2. Install the Python dependencies**

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**3. Configure the serial port**

Open `Source_Code/config.py` and set `SERIAL_PORT` to your Arduino's COM port (for example `"COM3"`).

**4. Run**

```bat
python Source_Code\main.py
```

Press **q** in the monitor window to quit. The signal returns to red and the port is released.

> The first run downloads the `yolov8n.pt` model automatically. Keep an internet connection for that
> first run, or place the weights file in the project root yourself.

**Run the tests** (no webcam, model or Arduino required):

```bat
python -m pytest Tests -v
```

---

## Configuration

Every tunable value is in `Source_Code/config.py`. Nothing else needs editing.

| Setting | What it controls | Default |
|---------|------------------|---------|
| `CAMERA_INDEX` | Which webcam to use | `0` |
| `MODEL_PATH` | YOLO weights file | `yolov8n.pt` |
| `CONFIDENCE_THRESHOLD` | Minimum detection confidence | `0.40` |
| `VEHICLE_CLASSES` | COCO classes counted as vehicles | car, motorcycle, bus, truck |
| `COUNT_WINDOW_SIZE` | Frames used for the median count | `5` |
| `LOW_MAX_VEHICLES` / `MEDIUM_MAX_VEHICLES` | Density thresholds | `3` / `7` |
| `RED_DURATION_S` | Red phase length | `3` |
| `GREEN_DURATION_S` | Green time per density | `5` / `8` / `12` |
| `SERIAL_PORT` / `SERIAL_BAUD_RATE` | Arduino connection | `COM3` / `9600` |

---

## Serial protocol

Python and the Arduino exchange plain ASCII lines, one command per line.

| Python sends | Arduino replies | Meaning |
|--------------|-----------------|---------|
| `PING` | `PONG` | Check the connection |
| `RED` | `OK RED` | Red on, green off |
| `GREEN` | `OK GREEN` | Green on, red off |
| anything else | `ERR UNKNOWN_COMMAND` | Rejected |

Python validates every command before sending it. The Arduino starts in red, sends `READY` at
power-up, and returns to red after 20 seconds without a valid command.

---

## Project structure

```
Zero_Lag_Traffic_Signal_Project/
├── Source_Code/          Python application (main, detection, counting, density, controller, serial, config)
├── Arduino_Code/         traffic_signal.ino: LED control firmware
├── Tests/                Unit tests for the logic modules
├── Documentation/        Abstract, problem, architecture, working principle, testing, references
├── Diagrams/             Block diagram, flowchart, circuit diagram (PNG and Graphviz source)
├── AI_Model/             Notes on the YOLOv8 model and its classes
├── Screenshots/          Reserved for screenshots of the running prototype
├── Demo/                 Reserved for the demonstration video
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Testing

| Area | How | Status |
|------|-----|--------|
| Density thresholds, green durations | `Tests/test_traffic_density.py` | Automated, passing |
| Vehicle filtering and smoothing | `Tests/test_vehicle_counting.py` | Automated, passing |
| Signal timing logic | `Tests/test_signal_controller.py` | Automated, passing |
| Serial command validation | `Tests/test_serial_protocol.py` | Automated, passing |
| Arduino firmware | Compile and upload in the Arduino IDE | Not yet done |
| Hardware integration, LED timing, watchdog | Manual checklist | Not yet done |
| Detection accuracy | Hand count vs system count on recorded footage | Not yet measured |

The full checklist and the current status are in
[Documentation/Testing and Results](Documentation/Testing_and_Results.md).

---

## Troubleshooting

| Symptom | What to check |
|---------|---------------|
| `Could not open webcam at index 0` | Close other apps using the camera, or set `CAMERA_INDEX = 1` |
| Model fails to download | Check your internet connection, or place `yolov8n.pt` in the project root |
| `Could not open COM3` | Wrong port, the Arduino IDE Serial Monitor is still open, or a charge-only USB cable |
| `No PONG from Arduino` | Sketch not uploaded, or baud rate is not 9600 |
| LEDs never change | Check the wiring to D8 and D9, the LED polarity and the resistors |
| Count jumps around | Improve the lighting, raise `CONFIDENCE_THRESHOLD` or increase `COUNT_WINDOW_SIZE` |
| `Monitor-only mode` | The Arduino is not connected. The vision and counting still run |

---

## Limitations

- **Counts visible vehicles, not distinct vehicles.** There is no tracking, so one vehicle can be counted in several frames.
- **Generic model.** The COCO-trained YOLOv8 nano model has not been tested on local traffic footage.
- **No lane or direction logic.** All visible vehicles are counted together.
- **Fixed phases.** There is no yellow phase, and the controller is a single two-state cycle.
- **Not safety-certified.** Do not use this to control real traffic.

---

## Roadmap

- [ ] Hardware integration tests and LED timing measurements
- [ ] Detection accuracy study on recorded local footage
- [ ] Dedicated two-wheeler detection and classification
- [ ] Pedestrian detection and protected crossing phases
- [ ] Vehicle tracking to count distinct vehicles
- [ ] Yellow phase with safety interlocks
- [ ] Emergency-vehicle prioritisation
- [ ] Multi-lane, multi-camera and multi-junction coordination

---

## Documentation

| Document | Contents |
|----------|----------|
| [Project Abstract](Documentation/Project_Abstract.md) | Summary, objectives and scope |
| [Problem Statement](Documentation/Problem_Statement.md) | Fixed-timing problems and their impact |
| [Proposed Solution](Documentation/Proposed_Solution.md) | How the adaptive system works |
| [System Architecture](Documentation/System_Architecture.md) | Layers, modules and design choices |
| [Working Principle](Documentation/Working_Principle.md) | Startup, detection, counting, timing, serial, firmware |
| [Hardware Requirements](Documentation/Hardware_Requirements.md) | Parts list and notes |
| [Software Requirements](Documentation/Software_Requirements.md) | Python packages and tools |
| [Testing and Results](Documentation/Testing_and_Results.md) | Test status and checklist |
| [Future Enhancements](Documentation/Future_Enhancements.md) | Planned work and known limitations |
| [References](Documentation/References.md) | Sources and tools |

---

## Team

**Team Zero Lag** · Chennai Institute of Technology, Tamil Nadu, India

- **Mohamed Irfan**
- **Hariharan T C**
- **Jenalton V**
- **Jeevan C**

---

## Acknowledgements

Built with [Ultralytics YOLOv8](https://docs.ultralytics.com), [OpenCV](https://opencv.org),
[PySerial](https://pyserial.readthedocs.io) and the [Arduino](https://www.arduino.cc) platform.

## Licence

Released under the [MIT Licence](LICENSE).
