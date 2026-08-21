from abc import ABC, abstractmethod


class I2CDevice(ABC):
    def __init__(self, address: int):
        if not 0 <= address <= 0x7F:
            raise ValueError("I2C address must be a 7-bit value")

        self.address = address
        self.bus = None
        self.registers = {}

    def connect(self, bus) -> None:
        if self.bus is not None:
            raise RuntimeError("Device is already connected to a bus")

        self.bus = bus

    def disconnect(self) -> None:
        self.bus = None

    def matches_address(self, address: int) -> bool:
        return self.address == address

    def acknowledge(self) -> None:
        if self.bus is None:
            raise RuntimeError("Device is not connected to a bus")

        self.bus.sda.pull_low(self)

    def release_sda(self) -> None:
        if self.bus is None:
            raise RuntimeError("Device is not connected to a bus")

        self.bus.sda.release(self)

    def read_register(self, register: int) -> int:
        if register not in self.registers:
            raise ValueError(
                f"Register 0x{register:02X} does not exist"
            )

        return self.registers[register]

    def write_register(self, register: int, value: int) -> None:
        if not 0 <= value <= 0xFF:
            raise ValueError("Register value must be between 0x00 and 0xFF")

        self.registers[register] = value


    def receive_byte(self, value: int) -> None:
        """
        Handle a byte received from the master.
        """
        raise NotImplementedError

    def transmit_bit(self, bit: int) -> None:
        if bit == 0:
            self.bus.sda.pull_low(self)
        else:
            self.bus.sda.release(self)

    def transmit_byte(self) -> int:
        """
        Provide a byte for the master to read.
        """
        raise NotImplementedError    

    def drive_sda(self, bit: int) -> None:
        if self.bus is None:
            raise RuntimeError("Device is not connected to a bus")

        if bit == 0:
            self.bus.sda.pull_low(self)
        else:
            self.bus.sda.release(self)

    @abstractmethod
    def reset(self) -> None:
        pass