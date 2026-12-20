import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Source_Code"))

import pytest
from traffic_density import classify_density, green_duration_for, LOW, MEDIUM, HIGH


@pytest.mark.parametrize("count,expected", [
    (0, LOW), (1, LOW), (3, LOW),          # Low: 0-3
    (4, MEDIUM), (5, MEDIUM), (7, MEDIUM), # Medium: 4-7
    (8, HIGH), (15, HIGH),                 # High: 8+
])
def test_density_boundaries(count, expected):
    assert classify_density(count) == expected


def test_negative_count_rejected():
    with pytest.raises(ValueError):
        classify_density(-1)


@pytest.mark.parametrize("density,seconds", [(LOW, 5), (MEDIUM, 8), (HIGH, 12)])
def test_green_durations(density, seconds):
    assert green_duration_for(density) == seconds


def test_unknown_density_rejected():
    with pytest.raises(ValueError):
        green_duration_for("UNKNOWN")
