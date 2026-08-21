import pytest
from i2c_sim.bus.bus import I2CBus
from i2c_sim.bus.signals import SignalState
from i2c_sim.master.master import I2CMaster
from i2c_sim.protocol.state_machine import I2CState


def test_bus_starts_idle():
    bus = I2CBus()

    assert bus.state == I2CState.IDLE
    assert bus.sda.state == SignalState.HIGH
    assert bus.scl.state == SignalState.HIGH


def test_start_condition():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.start()

    assert bus.state == I2CState.ADDRESS
    assert bus.sda.state == SignalState.LOW
    assert bus.scl.state == SignalState.HIGH


def test_stop_condition():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.start()
    master.stop()

    assert bus.state == I2CState.IDLE
    assert bus.sda.state == SignalState.HIGH
    assert bus.scl.state == SignalState.HIGH


def test_cannot_start_active_bus():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.start()

    with pytest.raises(RuntimeError):
        master.start()


def test_cannot_stop_idle_bus():
    bus = I2CBus()
    master = I2CMaster(bus)

    with pytest.raises(RuntimeError):
        master.stop()

def test_clock_starts_high():
    bus = I2CBus()
    master = I2CMaster(bus)

    assert bus.scl.state == SignalState.HIGH

def test_master_can_pull_clock_low():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.clock_low()

    assert bus.scl.state == SignalState.LOW

def test_master_can_release_clock():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.clock_low()
    master.clock_high()

    assert bus.scl.state == SignalState.HIGH

def test_write_zero():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.write_bit(0)

    assert bus.sda.state == SignalState.LOW
    assert bus.scl.state == SignalState.LOW

def test_write_one():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.write_bit(1)

    assert bus.sda.state == SignalState.HIGH
    assert bus.scl.state == SignalState.LOW

def test_write_bit_rejects_invalid_value():
    bus = I2CBus()
    master = I2CMaster(bus)

    with pytest.raises(ValueError):
        master.write_bit(2)