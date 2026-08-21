import pytest
from i2c_sim.devices.temperature import TemperatureSensor
from i2c_sim.bus.bus import I2CBus
from i2c_sim.devices.temperature import TemperatureSensor
from i2c_sim.master.master import I2CMaster


def test_temperature_sensor_has_default_address():
    sensor = TemperatureSensor()

    assert sensor.address == 0x48


def test_temperature_sensor_has_temperature():
    sensor = TemperatureSensor()

    assert sensor.temperature == 25


def test_temperature_sensor_device_id():
    sensor = TemperatureSensor()

    assert sensor.read_register(0x02) == 0x42


def test_temperature_sensor_configuration():
    sensor = TemperatureSensor()

    assert sensor.read_register(0x01) == 0x01

def test_master_can_write_temperature_sensor_register():
    bus = I2CBus()
    sensor = TemperatureSensor()
    master = I2CMaster(bus)

    bus.attach(sensor)

    master.write_register(
        address=0x48,
        register=TemperatureSensor.CONFIG_REGISTER,
        value=0x02,
    )

    assert sensor.read_register(
        TemperatureSensor.CONFIG_REGISTER
    ) == 0x02


def test_write_to_unknown_device_fails():
    bus = I2CBus()
    master = I2CMaster(bus)

    with pytest.raises(RuntimeError):
        master.write_register(
            address=0x50,
            register=0x01,
            value=0x02,
        )

def test_master_can_read_temperature():
    bus = I2CBus()
    sensor = TemperatureSensor()
    master = I2CMaster(bus)

    bus.attach(sensor)

    temperature = master.read_register(
        address=0x48,
        register=TemperatureSensor.TEMPERATURE_REGISTER,
    )

    assert temperature == 25

def test_master_can_read_device_id():
    bus = I2CBus()
    sensor = TemperatureSensor()
    master = I2CMaster(bus)

    bus.attach(sensor)

    device_id = master.read_register(
        address=0x48,
        register=TemperatureSensor.DEVICE_ID_REGISTER,
    )

    assert device_id == 0x42