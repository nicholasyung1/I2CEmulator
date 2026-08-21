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

    def acknowledge(self) -> None:
        """
        Pull SDA low to acknowledge a byte.
        """
        if self.bus is None:
            raise RuntimeError("Device is not connected to a bus")

        self.bus.sda.pull_low(self)

    def release_sda(self) -> None:
        """
        Release SDA so the pull-up can bring it HIGH.
        """
        if self.bus is None:
            raise RuntimeError("Device is not connected to a bus")

        self.bus.sda.release(self)

    def matches_address(self, address: int) -> bool:
        return self.address == address

    @abstractmethod
    def reset(self) -> None:
        pass