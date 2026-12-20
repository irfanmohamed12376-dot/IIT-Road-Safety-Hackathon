# System Architecture

## Layers

| Layer | Component | Responsibility |
|-------|-----------|----------------|
| Sensing | Laptop webcam | Live video capture |
| Perception | OpenCV + YOLOv8 | Frame handling and vehicle detection |
| Analysis | Vehicle counting, density classification | Count and classify traffic |
| Control | Signal controller | Decide phase durations and state changes |
| Communication | PySerial | USB serial link to the Arduino |
| Actuation | Arduino Uno + LEDs | Show the red or green signal |

## Block diagram

See `Diagrams/System_Block_Diagram.png`. The data path is:

Laptop Webcam → OpenCV Video Capture → YOLOv8 Vehicle Detection → Vehicle Counting →
Traffic Density Classification → Adaptive Timing → USB Serial → Arduino Uno →
Red LED / Green LED

## Software modules

| File | Role |
|------|------|
| `Source_Code/main.py` | Entry point, main loop, overlay, shutdown |
| `Source_Code/vehicle_detection.py` | YOLOv8 wrapper returning `Detection` records |
| `Source_Code/vehicle_counting.py` | Vehicle filtering and median smoothing |
| `Source_Code/traffic_density.py` | Low / Medium / High classification and green durations |
| `Source_Code/signal_controller.py` | Two-state RED/GREEN cycle with injectable clock |
| `Source_Code/serial_communication.py` | Serial connection, command validation, replies |
| `Source_Code/config.py` | All tunable settings |
| `Arduino_Code/traffic_signal.ino` | LED control firmware and watchdog |

## Circuit

See `Diagrams/Circuit_Diagram.png`. Pin D8 drives the red LED and pin D9 drives the green
LED, each through a 220 ohm resistor, with cathodes to GND. The Arduino is powered and
programmed over USB.

## Design choices

- **Python owns timing.** Phase durations live only in `config.py`, so there is one source of
  truth and no duplicated constants in the firmware.
- **Arduino is a simple, safe actuator.** It applies RED or GREEN and never drives both LEDs
  on at once.
- **Non-blocking logic on both sides.** The controller and the firmware never block the main
  loop for long periods.
