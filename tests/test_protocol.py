from i2c_sim.bus.bus import I2CBus
from i2c_sim.devices.device import I2CDevice
from i2c_sim.master.master import I2CMaster
from i2c_sim.bus.signals import SignalState


class MockDevice(I2CDevice):
    def reset(self):
        pass

def test_device_can_ack():
    bus = I2CBus()
    device = MockDevice(0x48)
    master = I2CMaster(bus)

    bus.attach(device)

    device.acknowledge()

    assert bus.sda.state == SignalState.LOW

def test_master_detects_ack():
    bus = I2CBus()
    master = I2CMaster(bus)
    device = MockDevice(0x48)

    bus.attach(device)

    master.clock_low()
    device.acknowledge()

    assert master.read_ack() is True

def test_master_detects_nack():
    bus = I2CBus()
    master = I2CMaster(bus)

    assert master.read_ack() is False