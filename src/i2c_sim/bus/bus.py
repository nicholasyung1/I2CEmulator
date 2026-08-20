from i2c_sim.bus.line import Line

class I2CBus:
    def __init__(self):
        self.sda = Line()
        self.scl = Line()

        self.devices = []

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