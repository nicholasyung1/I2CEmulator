from src.i2c_sim.bus.bus import I2CBus
from src.i2c_sim.devices.device import I2CDevice


class DemoDevice(I2CDevice):
    def reset(self):
        print(f"Resetting device 0x{self.address:02X}")


bus = I2CBus()

sensor = DemoDevice(0x48)
imu = DemoDevice(0x68)

bus.attach(sensor)
bus.attach(imu)

print(f"Devices connected: {bus.device_count()}")

print(f"SDA: {bus.sda.state.name}")
print(f"SCL: {bus.scl.state.name}")