# Working Principle

## Flowchart

See `Diagrams/System_Flowchart.png`. In short:

Start → Initialize webcam → Load YOLOv8 → Connect Arduino → Start in RED →
Capture frame → Detect vehicles → Count vehicles → Estimate density →
(red phase ends?) → Choose green duration → Send GREEN → (green phase ends?) →
Send RED → Repeat

## Startup

1. `main.py` opens the webcam (`CAMERA_INDEX`). If this fails, the program exits with an error.
2. `VehicleDetector` loads the YOLOv8 weights (`MODEL_PATH`).
3. `ArduinoLink` opens the serial port, waits for the Uno to reset, and sends `PING`. A `PONG`
   confirms the link. If the link fails, the program runs in monitor-only mode and retries
   every `SERIAL_RETRY_INTERVAL_S` seconds.
4. The signal controller starts in RED and `RED` is sent to the Arduino.

## YOLOv8 vehicle detection

Each frame is resized for inference (`INFERENCE_IMAGE_SIZE`) and passed to a pretrained
YOLOv8 nano model. The model returns bounding boxes with a class ID, a class name and a
confidence score for each object. Detections below `CONFIDENCE_THRESHOLD` are discarded by the
model call. The application then keeps only the vehicle classes listed in `config.VEHICLE_CLASSES`.

## Vehicle counting methodology

1. **Per-frame count:** the number of detections that are a vehicle class and meet the
   confidence threshold.
2. **Temporal smoothing:** the count is the median of the last `COUNT_WINDOW_SIZE` (5) per-frame
   counts. This reduces the effect of one frame with a missed or extra detection.

Limitation: this is not object tracking. The same vehicle seen in several frames is counted in
each of them. The count estimates how many vehicles are visible, not how many distinct vehicles
have passed.

## Traffic density classification

| Vehicle count | Density |
|---------------|---------|
| 0 - 3         | LOW     |
| 4 - 7         | MEDIUM  |
| 8 and above   | HIGH    |

Thresholds are set by `LOW_MAX_VEHICLES` and `MEDIUM_MAX_VEHICLES` in `config.py`.

## Adaptive timing algorithm

```
state = RED, phase_end = now + 3 s
loop each frame:
    if state == RED and now >= phase_end:
        duration = GREEN_DURATION_S[current density]   # 5, 8 or 12 s
        state = GREEN, phase_end = now + duration  -> send GREEN
    elif state == GREEN and now >= phase_end:
        state = RED, phase_end = now + 3 s          -> send RED
```

The green duration is chosen when the red phase ends, using the density at that moment. The
controller does not block; it is advanced once per frame.

## Python-Arduino serial communication

- Port and speed: USB serial at 9600 baud (`SERIAL_PORT`, `SERIAL_BAUD_RATE`).
- Messages are ASCII lines ending in newline.
- Python only sends commands from a fixed set (`PING`, `RED`, `GREEN`). `validate_command()` rejects
  anything else before it reaches the port.
- Each command is followed by one reply line with a timeout (`SERIAL_TIMEOUT_S`).
- Replies: `PONG`, `OK RED`, `OK GREEN`, or `ERR UNKNOWN_COMMAND`.
- Opening the port resets the Uno, so Python waits `SERIAL_RESET_DELAY_S` before sending.
- On a write or read error, the link is closed and the main loop continues. Reconnection is
  attempted at a low rate.

## Arduino LED control

- `RED` turns the red LED on and the green LED off. `GREEN` does the reverse. A helper
  (`setSignal`) turns both off before switching, so the LEDs never conflict.
- The sketch starts in RED and prints `READY`.
- Watchdog: if no valid command has been received for 20 seconds while green is on, the sketch
  returns to RED. Green durations are at most 12 seconds, so normal operation does not trigger it.
- Invalid commands get `ERR UNKNOWN_COMMAND` and do not reset the watchdog.

## Shutdown

Pressing `q` or Ctrl+C leaves the loop. The camera is released, `RED` is sent to the Arduino,
the port is closed and the windows are destroyed.
