from .line import Line
from i2c_sim.protocol.state_machine import I2CState


class I2CBus:
    def __init__(self):
        self.sda = Line()
        self.scl = Line()

        self.devices = []
        self.state = I2CState.IDLE

    def attach(self, device) -> None:
        if device in self.devices:
            raise ValueError("Device is already attached to the bus")

        self.devices.append(device)
        device.connect(self)

    def detach(self, device) -> None:
        self.devices.remove(device)
        device.disconnect()

    def device_count(self) -> int:
        return len(self.devices)

    def find_device(self, address: int):
        for device in self.devices:
            if device.address == address:
                return device

        return None