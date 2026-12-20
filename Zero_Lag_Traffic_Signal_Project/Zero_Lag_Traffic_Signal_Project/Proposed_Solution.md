# Proposed Solution

## Proposed system

A webcam-based monitoring system with adaptive signal control:

1. A laptop webcam observes the approach.
2. A pretrained YOLOv8 model detects vehicles frame by frame.
3. The count is smoothed and mapped to Low, Medium or High density.
4. At the start of each green phase, the green duration is set from the density:
   - Low: 5 s
   - Medium: 8 s
   - High: 12 s
5. An Arduino Uno switches a red or green LED as commanded over USB serial.

## What makes it different from a fixed cycle

The green duration is not fixed. It is chosen from the traffic present when the red phase
ends, using the same configuration file for every run.

## Proposed hardware and software

Hardware: laptop webcam, Arduino Uno, red LED, green LED, resistors, wires, USB cable.
Software: Python, OpenCV, Ultralytics YOLOv8, NumPy, PySerial, Arduino IDE / C++.

## Expected benefits (to be verified)

- Less time spent in red when there is little traffic.
- More green time when there is more traffic.
- A foundation for future rider and pedestrian safety features.

These are design intentions. No benefit has been measured in this project.
