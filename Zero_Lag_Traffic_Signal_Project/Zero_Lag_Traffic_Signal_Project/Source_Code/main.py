"""
Zero Lag - AI-Based Smart Traffic Signal Management System.

Entry point. Captures webcam frames, detects vehicles with YOLOv8, classifies
traffic density, runs the adaptive signal cycle, and sends RED/GREEN commands
to the Arduino Uno over USB serial.

Run from the Source_Code folder or the project root:
    python Source_Code/main.py

Press 'q' in the monitor window to quit.
"""

import sys
import time

import cv2

import config
from serial_communication import ArduinoLink
from signal_controller import GREEN, RED, SignalController
from traffic_density import classify_density
from vehicle_counting import VehicleCounter
from vehicle_detection import VehicleDetector


def draw_overlay(frame, detections, count, density, signal_state, remaining, link_ok):
    """Draw bounding boxes and the status panel onto the frame in place."""
    for det in detections:
        if det.class_id not in config.VEHICLE_CLASSES:
            continue
        cv2.rectangle(frame, (det.x1, det.y1), (det.x2, det.y2), (255, 255, 0), 2)
        label = f"{det.class_name} {det.confidence:.2f}"
        cv2.putText(frame, label, (det.x1, max(det.y1 - 6, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1, cv2.LINE_AA)

    lines = [
        f"Vehicles (smoothed): {count}",
        f"Traffic density: {density}",
        f"Signal: {signal_state or 'STARTING'}",
        f"Time left: {remaining:4.1f} s",
        f"Serial: {'CONNECTED' if link_ok else 'NOT CONNECTED'}",
    ]
    colour = {RED: (0, 0, 255), GREEN: (0, 200, 0)}.get(signal_state, (255, 255, 255))
    panel_h = 28 * len(lines) + 12
    cv2.rectangle(frame, (8, 8), (330, 8 + panel_h), (0, 0, 0), -1)
    for i, text in enumerate(lines):
        c = colour if text.startswith("Signal") else (255, 255, 255)
        cv2.putText(frame, text, (16, 32 + i * 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, c, 2, cv2.LINE_AA)
    return frame


def run() -> int:
    detector = VehicleDetector(config.MODEL_PATH)
    print(f"[INFO] YOLO model loaded: {config.MODEL_PATH}")

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    if not cap.isOpened():
        print(f"[ERROR] Could not open webcam at index {config.CAMERA_INDEX}. "
              "Check that no other app is using the camera.")
        return 1

    link = ArduinoLink()
    if not link.connect():
        print(f"[WARN] Arduino not connected: {link.last_error}")
        print("[WARN] Running in monitor-only mode; LEDs will not change.")
    next_retry = time.monotonic() + config.SERIAL_RETRY_INTERVAL_S

    counter = VehicleCounter()
    controller = SignalController()
    event = controller.start()
    link_ok = link.connected
    if link_ok:
        link.send(event.state)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("[ERROR] Failed to read a frame from the webcam.")
                break

            detections = detector.detect(frame)
            count = counter.update(detections)
            density = classify_density(count)

            new_event = controller.update(density)
            if new_event is not None:
                print(f"[SIGNAL] {new_event.state} for {new_event.duration_s:.0f} s "
                      f"(density {density}, count {count})")
                if link.connected:
                    link_ok = link.send(new_event.state)
                    if not link_ok:
                        print(f"[WARN] Command failed: {link.last_error}")

            # Try to reconnect at a low rate if the link dropped.
            if not link.connected and time.monotonic() >= next_retry:
                link_ok = link.connect()
                if link_ok and controller.state is not None:
                    link.send(controller.state)
                next_retry = time.monotonic() + config.SERIAL_RETRY_INTERVAL_S
            link_ok = link.connected

            draw_overlay(frame, detections, count, density,
                         controller.state, controller.remaining(), link_ok)
            cv2.imshow(config.WINDOW_NAME, frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user.")
    finally:
        # Safe shutdown: release camera, put signal in red, close the port.
        cap.release()
        link.close(send_red=True)
        cv2.destroyAllWindows()
        print("[INFO] Shutdown complete.")
    return 0


if __name__ == "__main__":
    sys.exit(run())
