"""
Central configuration for the Zero Lag traffic signal prototype.

All tunable values live here so that the rest of the code base contains no
hard-coded hardware or timing constants. Edit this file to match your setup.
"""

# --- Video / model -----------------------------------------------------------
CAMERA_INDEX = 0                 # 0 = default laptop webcam
MODEL_PATH = "yolov8n.pt"        # Pretrained COCO model; downloaded by Ultralytics on first run
CONFIDENCE_THRESHOLD = 0.40      # Minimum detection confidence (0-1)
INFERENCE_IMAGE_SIZE = 480       # Frame width/height passed to YOLO for faster CPU inference

# COCO class IDs for the vehicle classes counted by the prototype.
VEHICLE_CLASSES = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}

# --- Vehicle counting --------------------------------------------------------
COUNT_WINDOW_SIZE = 5            # Median is taken over this many recent frames to damp flicker

# --- Traffic density thresholds (vehicle count, inclusive) -------------------
LOW_MAX_VEHICLES = 3             # 0 .. 3   -> Low
MEDIUM_MAX_VEHICLES = 7          # 4 .. 7   -> Medium
                                 # 8 and above -> High

# --- Signal timing (seconds) -------------------------------------------------
RED_DURATION_S = 3
GREEN_DURATION_S = {
    "LOW": 5,
    "MEDIUM": 8,
    "HIGH": 12,
}

# --- Serial link to Arduino Uno ----------------------------------------------
SERIAL_PORT = "COM3"             # Windows example. Check Device Manager / Arduino IDE.
SERIAL_BAUD_RATE = 9600
SERIAL_TIMEOUT_S = 1.0           # Read timeout for replies from Arduino
SERIAL_RESET_DELAY_S = 2.0       # Arduino Uno resets when the port opens; wait for it
SERIAL_RETRY_INTERVAL_S = 5.0    # Seconds between reconnection attempts

# --- Display -----------------------------------------------------------------
WINDOW_NAME = "Zero Lag - Traffic Monitor"
