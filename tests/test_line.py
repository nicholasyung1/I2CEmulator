from i2c_sim.bus.signals import SignalState
from i2c_sim.bus.line import Line


def test_line_defaults_high():
    line = Line()

    assert line.state == SignalState.HIGH


def test_driver_can_pull_line_low():
    line = Line()
    driver = object()

    line.pull_low(driver)

    assert line.state == SignalState.LOW


def test_releasing_line_returns_it_high():
    line = Line()
    driver = object()

    line.pull_low(driver)
    line.release(driver)

    assert line.state == SignalState.HIGH

    def test_multiple_devices_can_pull_line_low():
        line = Line()

    device_a = object()
    device_b = object()

    line.pull_low(device_a)
    line.pull_low(device_b)

    assert line.state == SignalState.LOW

    line.release(device_a)

    assert line.state == SignalState.LOW

    line.release(device_b)

    assert line.state == SignalState.HIGH