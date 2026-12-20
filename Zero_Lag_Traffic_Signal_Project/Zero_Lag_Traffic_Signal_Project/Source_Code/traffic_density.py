"""
Traffic density classification.

Converts a vehicle count into one of three density levels using the
thresholds defined in config.py.
"""

import config

LOW = "LOW"
MEDIUM = "MEDIUM"
HIGH = "HIGH"


def classify_density(vehicle_count: int) -> str:
    """Return LOW, MEDIUM or HIGH for a non-negative vehicle count.

    Raises ValueError for negative counts, which cannot occur from a valid count.
    """
    if vehicle_count < 0:
        raise ValueError(f"vehicle_count must be >= 0, got {vehicle_count}")
    if vehicle_count <= config.LOW_MAX_VEHICLES:
        return LOW
    if vehicle_count <= config.MEDIUM_MAX_VEHICLES:
        return MEDIUM
    return HIGH


def green_duration_for(density: str) -> int:
    """Return the configured green-phase duration in seconds for a density level."""
    try:
        return config.GREEN_DURATION_S[density]
    except KeyError as exc:
        raise ValueError(f"Unknown density level: {density!r}") from exc
