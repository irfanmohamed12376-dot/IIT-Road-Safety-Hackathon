"""
Adaptive signal controller.

Runs a simple two-state cycle: RED for a fixed duration, then GREEN for a
duration chosen from the traffic density at the moment the green phase starts.

The controller does not block. The main loop calls update() once per frame
and acts on any events returned. The clock is injectable so the timing logic
can be unit-tested without waiting in real time.
"""

import time
from dataclasses import dataclass
from typing import Callable, Optional

import config
from traffic_density import green_duration_for

RED = "RED"
GREEN = "GREEN"


@dataclass(frozen=True)
class SignalEvent:
    """A change of signal state that must be sent to the hardware."""
    state: str          # RED or GREEN
    duration_s: float   # How long this state lasts


class SignalController:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._state: Optional[str] = None
        self._phase_end: float = 0.0
        self._last_density: Optional[str] = None

    @property
    def state(self) -> Optional[str]:
        return self._state

    def start(self) -> SignalEvent:
        """Begin the cycle with a red phase (the safe starting state)."""
        return self._enter(RED, config.RED_DURATION_S)

    def update(self, density: str) -> Optional[SignalEvent]:
        """Advance the cycle. Returns a SignalEvent when the state changes, else None.

        `density` is the current LOW/MEDIUM/HIGH level. It is used only when the
        red phase ends and the next green duration is chosen.
        """
        self._last_density = density
        if self._state is None:
            return self.start()
        if self.remaining() > 0:
            return None
        if self._state == RED:
            duration = green_duration_for(density)
            return self._enter(GREEN, duration)
        return self._enter(RED, config.RED_DURATION_S)

    def remaining(self) -> float:
        """Seconds left in the current phase (0 if no phase is active)."""
        if self._state is None:
            return 0.0
        return max(0.0, self._phase_end - self._clock())

    def _enter(self, state: str, duration: float) -> SignalEvent:
        self._state = state
        self._phase_end = self._clock() + duration
        return SignalEvent(state=state, duration_s=duration)
