import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Source_Code"))

import config
from vehicle_detection import Detection
from vehicle_counting import count_vehicles, is_valid_vehicle, VehicleCounter


def det(class_id=2, conf=0.9):
    return Detection(class_id=class_id, class_name=str(class_id), confidence=conf,
                     x1=0, y1=0, x2=10, y2=10)


def test_vehicle_classes_are_counted():
    dets = [det(2), det(3), det(5), det(7)]   # car, motorcycle, bus, truck
    assert count_vehicles(dets) == 4


def test_non_vehicle_classes_ignored():
    dets = [det(0), det(16)]                  # person, dog in COCO
    assert count_vehicles(dets) == 0


def test_low_confidence_ignored():
    dets = [det(2, conf=config.CONFIDENCE_THRESHOLD - 0.01), det(2, conf=0.95)]
    assert count_vehicles(dets) == 1


def test_is_valid_vehicle_threshold_is_inclusive():
    assert is_valid_vehicle(det(2, conf=config.CONFIDENCE_THRESHOLD))


def test_counter_median_smooths_single_frame_spike():
    counter = VehicleCounter(window_size=5)
    for _ in range(4):
        counter.update([det(2)] * 3)          # steady 3 vehicles
    assert counter.update([det(2)] * 12) == 3  # one spike does not change the median


def test_counter_reset_clears_history():
    counter = VehicleCounter(window_size=3)
    counter.update([det(2)] * 5)
    counter.reset()
    assert counter.update([]) == 0


def test_counter_rejects_bad_window():
    import pytest
    with pytest.raises(ValueError):
        VehicleCounter(window_size=0)
