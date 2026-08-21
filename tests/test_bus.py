from i2c_sim.bus.bus import I2CBus
from i2c_sim.bus.signals import SignalState
from i2c_sim.devices.device import I2CDevice
from i2c_sim.master.master import I2CMaster
from i2c_sim.protocol.address import AckResult


class MockDevice(I2CDevice):
    def __init__(self, address):
        super().__init__(address)
        self.read_requested = False

    def reset(self):
        pass


def test_bus_starts_empty():
    bus = I2CBus()

    assert bus.device_count() == 0


def test_device_can_attach():
    bus = I2CBus()
    device = MockDevice(0x48)

    bus.attach(device)

    assert bus.device_count() == 1
    assert device.bus is bus


def test_device_can_detach():
    bus = I2CBus()
    device = MockDevice(0x48)

    bus.attach(device)
    bus.detach(device)

    assert bus.device_count() == 0
    assert device.bus is None


def test_find_device_by_address():
    bus = I2CBus()
    device = MockDevice(0x48)

    bus.attach(device)

    assert bus.find_device(0x48) is device


def test_find_device_returns_none_for_unknown_address():
    bus = I2CBus()
    device = MockDevice(0x48)

    bus.attach(device)

    assert bus.find_device(0x50) is None


def test_master_can_address_device():
    bus = I2CBus()
    master = I2CMaster(bus)
    device = MockDevice(0x48)

    bus.attach(device)

    master.start()

    result = master.address(0x48)

    assert result == AckResult.ACK


def test_master_gets_nack_for_unknown_address():
    bus = I2CBus()
    master = I2CMaster(bus)

    master.start()

    result = master.address(0x50)

    assert result == AckResult.NACK


def test_bus_can_write_bit():
    bus = I2CBus()

    class Driver:
        pass

    driver = Driver()

    bus.write_bit(0, driver)

    assert bus.sda.state == SignalState.LOW
    assert bus.scl.state == SignalState.LOW


def test_bus_can_write_one_bit():
    bus = I2CBus()

    class Driver:
        pass

    driver = Driver()

    bus.write_bit(1, driver)

    assert bus.sda.state == SignalState.HIGH
    assert bus.scl.state == SignalState.LOW


def test_bus_can_write_byte():
    bus = I2CBus()

    class Driver:
        pass

    driver = Driver()

    bus.write_byte_bits(0xA5, driver)

    assert bus.scl.state == SignalState.LOW