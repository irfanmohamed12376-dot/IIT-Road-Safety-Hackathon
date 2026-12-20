import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Source_Code"))

import config
from signal_controller import SignalController, RED, GREEN
from traffic_density import LOW, MEDIUM, HIGH


class FakeClock:
    def __init__(self):
        self.now = 0.0
    def __call__(self):
        return self.now
    def advance(self, seconds):
        self.now += seconds


def test_cycle_starts_red():
    clock = FakeClock()
    ctrl = SignalController(clock=clock)
    event = ctrl.start()
    assert event.state == RED
    assert event.duration_s == config.RED_DURATION_S
    assert ctrl.state == RED


def test_no_change_before_red_expires():
    clock = FakeClock()
    ctrl = SignalController(clock=clock)
    ctrl.start()
    clock.advance(config.RED_DURATION_S - 0.5)
    assert ctrl.update(HIGH) is None


def test_red_then_green_uses_density_at_red_end():
    clock = FakeClock()
    ctrl = SignalController(clock=clock)
    ctrl.start()
    clock.advance(config.RED_DURATION_S)
    event = ctrl.update(MEDIUM)
    assert event.state == GREEN
    assert event.duration_s == config.GREEN_DURATION_S["MEDIUM"]


def test_green_duration_follows_density():
    for density, seconds in [(LOW, 5), (MEDIUM, 8), (HIGH, 12)]:
        clock = FakeClock()
        ctrl = SignalController(clock=clock)
        ctrl.start()
        clock.advance(config.RED_DURATION_S)
        assert ctrl.update(density).duration_s == seconds


def test_green_returns_to_red():
    clock = FakeClock()
    ctrl = SignalController(clock=clock)
    ctrl.start()
    clock.advance(config.RED_DURATION_S)
    ctrl.update(LOW)                          # enter green (5 s)
    clock.advance(config.GREEN_DURATION_S["LOW"])
    event = ctrl.update(LOW)
    assert event.state == RED


def test_remaining_time_counts_down_and_floors_at_zero():
    clock = FakeClock()
    ctrl = SignalController(clock=clock)
    ctrl.start()
    clock.advance(1.0)
    assert ctrl.remaining() == config.RED_DURATION_S - 1.0
    clock.advance(100.0)
    assert ctrl.remaining() == 0.0


def test_remaining_is_zero_before_start():
    assert SignalController(clock=FakeClock()).remaining() == 0.0
