from i2c_sim.bus.bus import I2CBus
from i2c_sim.bus.signals import SignalState
from i2c_sim.protocol.state_machine import I2CState
from i2c_sim.protocol.address import AckResult


class I2CMaster:
    def __init__(self, bus: I2CBus):
        self.bus = bus

    def start(self) -> None:
        if self.bus.state != I2CState.IDLE:
            raise RuntimeError("Cannot generate START while bus is active")

        if self.bus.scl.state != SignalState.HIGH:
            raise RuntimeError("Cannot generate START while SCL is LOW")

        self.bus.sda.pull_low(self)
        self.bus.state = I2CState.ACTIVE

    def stop(self) -> None:
        if self.bus.state != I2CState.ACTIVE:
            raise RuntimeError("Cannot generate STOP while bus is idle")

        if self.bus.scl.state != SignalState.HIGH:
            raise RuntimeError("Cannot generate STOP while SCL is LOW")

        self.bus.sda.release(self)
        self.bus.state = I2CState.IDLE

    def clock_low(self) -> None:
        self.bus.scl.pull_low(self)

    def clock_high(self) -> None:
        self.bus.scl.release(self)


    def write_bit(self, bit: int) -> None:
        if bit not in (0, 1):
            raise ValueError("Bit must be 0 or 1")

        # SCL must start LOW before changing SDA.
        self.clock_low()

        if bit == 0:
            self.bus.sda.pull_low(self)
        else:
            self.bus.sda.release(self)

        # Slave samples SDA while SCL is HIGH.
        self.clock_high()

        # Complete the clock cycle.
        self.clock_low()

    def read_ack(self) -> bool:
        """
        Read the ACK/NACK bit from the receiving device.

        Returns:
            True if ACK was received.
            False if NACK was received.
        """
        self.clock_low()

        # Release SDA so the receiver can control it.
        self.bus.sda.release(self)

        self.clock_high()

        acknowledged = self.bus.sda.state == SignalState.LOW

        self.clock_low()

        return acknowledged

    def address(self, address: int, read: bool = False) -> AckResult:
        if not 0 <= address <= 0x7F:
            raise ValueError("I2C address must be a 7-bit value")

        device = self.bus.find_device(address)

        address_byte = (address << 1) | int(read)

        self.write_byte_bits(address_byte)

        if device is not None:
            device.acknowledge()

        acknowledged = self.read_ack()

        if device is not None:
            device.release_sda()

        if acknowledged:
            return AckResult.ACK

        return AckResult.NACK


    def write_byte_bits(self, value: int) -> None:
        if not 0 <= value <= 0xFF:
            raise ValueError("Byte must be between 0x00 and 0xFF")

        for bit_position in range(7, -1, -1):
            bit = (value >> bit_position) & 1
            self.write_bit(bit)


    def write_byte(self, value: int) -> AckResult:
        self.write_byte_bits(value)

        if self.read_ack():
            return AckResult.ACK

        return AckResult.NACK