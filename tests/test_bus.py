from i2c_sim.bus.bus import I2CBus
from i2c_sim.devices.device import I2CDevice


class TestDevice(I2CDevice):
    def reset(self):
        pass


def test_bus_starts_empty():
    bus = I2CBus()

    assert bus.device_count() == 0


def test_device_can_attach():
    bus = I2CBus()
    device = TestDevice(0x48)

    bus.attach(device)

    assert bus.device_count() == 1
    assert device.bus is bus


def test_device_can_detach():
    bus = I2CBus()
    device = TestDevice(0x48)

    bus.attach(device)
    bus.detach(device)

    assert bus.device_count() == 0
    assert device.bus is None