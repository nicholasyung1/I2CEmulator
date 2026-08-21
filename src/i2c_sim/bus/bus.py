from .line import Line
from .signals import SignalState
from i2c_sim.protocol.state_machine import I2CState


class I2CBus:
    def __init__(self):
        self.sda = Line()
        self.scl = Line()

        self.devices = []
        self.state = I2CState.IDLE
        self.active_device = None
        self.read_value = None
        self.read_bit_position = 7

    def clock_low(self, driver) -> None:
        self.scl.pull_low(driver)


    def clock_high(self, driver) -> None:
        self.scl.release(driver)


    def pull_sda_low(self, driver) -> None:
        self.sda.pull_low(driver)


    def release_sda(self, driver) -> None:
        self.sda.release(driver)


    def attach(self, device) -> None:
        if device in self.devices:
            raise ValueError("Device is already attached to the bus")

        self.devices.append(device)
        device.connect(self)

    def detach(self, device) -> None:
        self.devices.remove(device)
        device.disconnect()

        if self.active_device is device:
            self.active_device = None

    def device_count(self) -> int:
        return len(self.devices)

    def find_device(self, address: int):
        for device in self.devices:
            if device.address == address:
                return device

        return None

    def select_device(self, address: int):
        self.active_device = self.find_device(address)
        return self.active_device

    def clear_active_device(self) -> None:
        self.active_device = None

    def receive_byte(self, value: int) -> bool:
        """
        Deliver a byte from the master to the active device.

        Returns True if the active device ACKs the byte.
        """
        if self.active_device is None:
            return False

        self.active_device.receive_byte(value)
        self.active_device.acknowledge()

        return True

    def transmit_byte(self) -> int:
        """
        Request a byte from the active device.
        """
        if self.active_device is None:
            raise RuntimeError("No active device")

        return self.active_device.transmit_byte()

    def write_bit(self, bit: int, driver) -> None:
        if bit not in (0, 1):
            raise ValueError("Bit must be 0 or 1")

        self.clock_low(driver)

        if bit == 0:
            self.pull_sda_low(driver)
        else:
            self.release_sda(driver)

        self.clock_high(driver)
        self.clock_low(driver)

    def write_byte_bits(self, value: int, driver) -> None:
        if not 0 <= value <= 0xFF:
            raise ValueError("Byte must be between 0x00 and 0xFF")

        for bit_position in range(7, -1, -1):
            bit = (value >> bit_position) & 1
            self.write_bit(bit, driver)

    def read_bit(self, driver) -> int:
        if self.active_device is None:
            raise RuntimeError("No active device")

        self.clock_low(driver)

        # Device determines SDA.
        bit = self.active_device.transmit_bit()
        self.active_device.drive_sda(bit)
        self.clock_high(driver)

        result = (
            1
            if self.sda.state == SignalState.HIGH
            else 0
        )

        self.clock_low(driver)
        self.active_device.release_sda()

        return result

    def read_byte(self, driver) -> int:
        value = 0

        for _ in range(8):
            value = (value << 1) | self.read_bit(driver)

        return value


    def read_ack(self, driver) -> bool:
        self.clock_low(driver)

        self.release_sda(driver)

        self.clock_high(driver)

        acknowledged = self.sda.state == SignalState.LOW

        self.clock_low(driver)

        return acknowledged

    def send_ack(self, driver) -> None:
        self.clock_low(driver)
        self.pull_sda_low(driver)
        self.clock_high(driver)
        self.clock_low(driver)
        self.release_sda(driver)

    def send_nack(self, driver) -> None:
        self.clock_low(driver)
        self.release_sda(driver)
        self.clock_high(driver)
        self.clock_low(driver)