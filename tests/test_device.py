import pytest

from i2c_sim.devices.device import I2CDevice


class MockDevice(I2CDevice):
    def reset(self):
        pass


def test_device_can_read_register():
    device = MockDevice(0x48)
    device.registers[0x00] = 0x19

    assert device.read_register(0x00) == 0x19


def test_device_can_write_register():
    device = MockDevice(0x48)

    device.write_register(0x00, 0x25)

    assert device.read_register(0x00) == 0x25


def test_reading_missing_register_fails():
    device = MockDevice(0x48)

    with pytest.raises(ValueError):
        device.read_register(0xFF)


def test_register_rejects_invalid_value():
    device = MockDevice(0x48)

    with pytest.raises(ValueError):
        device.write_register(0x00, 0x100)