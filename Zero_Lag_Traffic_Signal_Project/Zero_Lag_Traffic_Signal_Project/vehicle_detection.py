"""
YOLOv8 vehicle detection.

Wraps an Ultralytics YOLOv8 model and returns detections as plain Detection
records. Heavy dependencies (torch, ultralytics, cv2) are imported lazily so
that the counting, density and controller logic can be unit-tested without
them installed.
"""

from dataclasses import dataclass

import config


@dataclass(frozen=True)
class Detection:
    """One object detected in a frame."""
    class_id: int
    class_name: str
    confidence: float
    x1: int
    y1: int
    x2: int
    y2: int


class VehicleDetector:
    """Runs YOLOv8 inference on single frames."""

    def __init__(self, model_path: str = config.MODEL_PATH):
        # Lazy import: ultralytics is only needed when the detector is actually used.
        from ultralytics import YOLO
        self._model = YOLO(model_path)

    def detect(self, frame) -> list[Detection]:
        """Run inference on a BGR frame and return all detections.

        Filtering to vehicle classes and confidence is done in vehicle_counting.py,
        so this method returns every detection the model produces.
        """
        results = self._model.predict(
            frame,
            imgsz=config.INFERENCE_IMAGE_SIZE,
            conf=config.CONFIDENCE_THRESHOLD,
            verbose=False,
        )
        detections: list[Detection] = []
        if not results:
            return detections
        names = results[0].names
        for box in results[0].boxes:
            class_id = int(box.cls[0])
            x1, y1, x2, y2 = (int(v) for v in box.xyxy[0].tolist())
            detections.append(Detection(
                class_id=class_id,
                class_name=names.get(class_id, str(class_id)),
                confidence=float(box.conf[0]),
                x1=x1, y1=y1, x2=x2, y2=y2,
            ))
        return detections
