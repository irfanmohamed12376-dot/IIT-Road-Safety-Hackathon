# Testing and Results

This document separates what has been checked from what has not. No experimental results or
accuracy figures are reported, because none have been measured.

## 1. Unit tests (software logic)

Location: `Tests/`. Run with `python -m pytest Tests -v`. The tests need no webcam, model
weights or Arduino.

| Test file | Covers |
|-----------|--------|
| `test_traffic_density.py` | Density boundaries (0, 3, 4, 7, 8), negative counts, green durations |
| `test_vehicle_counting.py` | Vehicle class filtering, confidence threshold, median smoothing, reset |
| `test_signal_controller.py` | RED start, phase timing with a fake clock, density-based green, return to red |
| `test_serial_protocol.py` | Accepted and rejected command strings |

Status: the suite was run in the build environment and all 36 tests passed. Re-run it on your
own machine to confirm.

## 2. Firmware

The Arduino sketch uses only the core Arduino API. It has not been compiled in this environment.
Compile and upload it with the Arduino IDE before the hardware test.

## 3. Hardware and integration tests (NOT YET PERFORMED)

The following have **not** been carried out and must be done on the physical setup:

- [ ] Webcam opens at the configured index and shows a live feed.
- [ ] YOLOv8 loads and produces boxes on real footage.
- [ ] Serial handshake succeeds (`PING` → `PONG`) on the chosen COM port.
- [ ] Each command produces the correct LED state (`RED`, `GREEN`).
- [ ] Only one LED is on at any time.
- [ ] Phase durations on the LEDs match 3 s red and 5 / 8 / 12 s green.
- [ ] Watchdog returns the signal to red after 20 s with no commands (test by stopping Python).
- [ ] Unplugging the USB cable: the program continues in monitor-only mode and reconnects.
- [ ] Clean shutdown with `q` leaves the LEDs in red.

## 4. Detection and counting accuracy (NOT YET MEASURED)

No precision, recall, count error or detection rate has been measured. To measure this, record
footage, hand-count the vehicles in sampled frames, and compare with the system's count. Report
results only after this is done.

## 5. Results and observations

No experimental results are claimed in this repository. Observations will be added here after
the hardware tests above are completed.

## 6. Safety

This is a prototype for demonstration. It has not been assessed against any traffic-signal
standard and must not be used to control real traffic.
