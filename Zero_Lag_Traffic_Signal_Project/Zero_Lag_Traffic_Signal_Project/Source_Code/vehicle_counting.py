"""
Vehicle counting.

Filters raw detections down to valid vehicles and smooths the per-frame count
with a short median window to reduce flicker.

NOTE: This is a per-frame count with temporal smoothing. It does NOT track
individual vehicles across frames, so it cannot tell whether two frames show
the same vehicle.
"""

from collections import deque
from statistics import median

import config
from vehicle_detection import Detection


def is_valid_vehicle(det: Detection) -> bool:
    """A detection counts only if it is a configured vehicle class above the confidence threshold."""
    return det.class_id in config.VEHICLE_CLASSES and det.confidence >= config.CONFIDENCE_THRESHOLD


def count_vehicles(detections: list[Detection]) -> int:
    """Number of valid vehicle detections in a single frame."""
    return sum(1 for det in detections if is_valid_vehicle(det))


class VehicleCounter:
    """Smooths per-frame counts using a median over the last N frames."""

    def __init__(self, window_size: int = config.COUNT_WINDOW_SIZE):
        if window_size < 1:
            raise ValueError("window_size must be at least 1")
        self._history: deque[int] = deque(maxlen=window_size)

    def update(self, detections: list[Detection]) -> int:
        """Add the current frame's detections and return the smoothed count."""
        self._history.append(count_vehicles(detections))
        return int(median(self._history))

    def reset(self) -> None:
        self._history.clear()
