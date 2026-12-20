# Project Abstract

## Abstract

ZERO LAG is a prototype intelligent traffic signal system. A laptop webcam captures
live traffic video. A pretrained YOLOv8 model detects cars, motorcycles, buses and
trucks in each frame, and the program counts them and classifies traffic density as
Low, Medium or High. Based on that density, the program sets the green-signal duration
(5, 8 or 12 seconds) with a fixed 3-second red phase. The timing commands are sent over
USB serial to an Arduino Uno, which drives a red and a green LED.

The prototype shows how adaptive timing can replace purely fixed-duration signals. It
is a demonstration of the approach, not a deployed traffic controller, and its road-safety
benefit has not been measured.

## Introduction

Most signalised junctions still run fixed cycles. Each approach receives the same green
time whatever the traffic, so green time can be wasted when an approach is nearly empty,
and a busy approach may clear too slowly. Excess waiting and unpredictable queueing are
part of the wider road-safety picture, which affects two-wheeler riders and pedestrians
in particular. ZERO LAG explores a low-cost way to make green time respond to the
vehicles actually present.

## Objectives

1. Detect and count vehicles from live webcam video using YOLOv8.
2. Classify traffic density with configurable thresholds.
3. Set green duration from density (5 / 8 / 12 s) with a 3 s red phase.
4. Drive red and green LEDs from an Arduino Uno over USB serial.
5. Keep the code modular, configurable, documented and unit-tested where possible.
6. Be explicit about what is implemented and what is not.

## Scope

Implemented: webcam monitoring, vehicle detection and counting, density classification,
adaptive two-state signal timing, Python-Arduino serial control, a monitoring display,
and unit tests for the logic modules.

Not implemented: pedestrian detection, dedicated two-wheeler detection, vehicle tracking,
a yellow phase, multi-lane or multi-camera operation, and any real-road deployment.

## Conclusion

ZERO LAG demonstrates a working pipeline from camera input to LED signal control. Its
logic is modular and tested in isolation, and its serial protocol is documented and
validated on the command set. Validation on the physical rig, measurement of detection
accuracy and any safety assessment remain future work. See `Testing_and_Results.md`.
