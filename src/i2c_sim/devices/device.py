from abc import ABC, abstractmethod


class I2CDevice(ABC):
    def __init__(self, address: int):
        if not 0 <= address <= 0x7F:
            raise ValueError("I2C address must be a 7-bit value")

        self.address = address
        self.bus = None

    def connect(self, bus) -> None:
        if self.bus is not None:
            raise RuntimeError("Device is already connected to a bus")

        self.bus = bus

    def disconnect(self) -> None:
        self.bus = None

    @abstractmethod
    def reset(self) -> None:
        pass