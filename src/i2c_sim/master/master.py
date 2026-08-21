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

        self.bus.pull_sda_low(self)
        self.bus.state = I2CState.ADDRESS

    def repeated_start(self) -> None:
        if self.bus.state == I2CState.IDLE:
            raise RuntimeError(
                "Cannot generate repeated START while bus is idle"
            )

        # The ACK cycle leaves SCL LOW. A START condition
        # requires SCL to be HIGH.
        self.bus.clock_high(self)

        if self.bus.scl.state != SignalState.HIGH:
            raise RuntimeError(
                "Cannot generate repeated START while SCL is LOW"
            )

        # Repeated START:
        # SDA transitions HIGH -> LOW while SCL is HIGH.
        self.bus.pull_sda_low(self)

        self.bus.state = I2CState.ADDRESS

    def stop(self) -> None:
        if self.bus.state == I2CState.IDLE:
            raise RuntimeError("Cannot generate STOP while bus is idle")

        self.bus.clock_high(self)

        self.bus.release_sda(self)

        self.bus.state = I2CState.IDLE
        self.bus.clear_active_device()


    def clock_low(self) -> None:
        self.bus.scl.pull_low(self)

    def clock_high(self) -> None:
        self.bus.scl.release(self)

    def read_bit(self) -> int:
        return self.bus.read_bit(self)

    def read_byte(self) -> int:
        return self.bus.read_byte(self)

    def write_bit(self, bit: int) -> None:
        self.bus.write_bit(bit, self)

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

        device = self.bus.select_device(address)
        address_byte = (address << 1) | int(read)
        self.write_byte_bits(address_byte)

        if device is not None:
            if read:
                device.prepare_transmit()

            device.acknowledge()

        acknowledged = self.bus.read_ack(self)

        if device is not None:
            device.release_sda()

        if not acknowledged:
            self.bus.clear_active_device()
            return AckResult.NACK

        self.bus.state = I2CState.READ if read else I2CState.WRITE

        return AckResult.ACK


    def write_byte_bits(self, value: int) -> None:
        self.bus.write_byte_bits(value, self)


    def write_byte(self, value: int) -> AckResult:
        self.write_byte_bits(value)
        device = self.bus.active_device

        if device is not None:
            device.receive_byte(value)
            device.acknowledge()

        acknowledged = self.bus.read_ack(self)

        if device is not None:
            device.release_sda()

        return (
            AckResult.ACK
            if acknowledged
            else AckResult.NACK
        )


    def write_register(
        self,
        address: int,
        register: int,
        value: int
    ) -> None:

        if not 0 <= register <= 0xFF:
            raise ValueError("Register must be an 8-bit value")

        if not 0 <= value <= 0xFF:
            raise ValueError("Value must be an 8-bit value")

        self.start()

        result = self.address(address, read=False)

        if result != AckResult.ACK:
            self.stop()
            raise RuntimeError(
                f"No device acknowledged address 0x{address:02X}"
            )

        if self.write_byte(register) != AckResult.ACK:
            self.stop()
            raise RuntimeError("Device did not acknowledge register")

        if self.write_byte(value) != AckResult.ACK:
            self.stop()
            raise RuntimeError("Device did not acknowledge data")

        self.stop()
        self.bus.clear_active_device()


    def send_ack(self) -> None:
        self.bus.send_ack(self)


    def send_nack(self) -> None:
        self.bus.send_nack(self)


    def read_register(self, address: int, register: int) -> int:
        if not 0 <= register <= 0xFF:
            raise ValueError("Register must be an 8-bit value")

        self.start()

        # Tell the device which register we want.
        result = self.address(address, read=False)

        if result != AckResult.ACK:
            self.stop()
            raise RuntimeError(
                f"No device acknowledged address 0x{address:02X}"
            )

        result = self.write_byte(register)

        if result != AckResult.ACK:
            self.stop()
            raise RuntimeError("Device did not acknowledge register")

        # Change direction.
        self.repeated_start()

        result = self.address(address, read=True)

        if result != AckResult.ACK:
            self.stop()
            raise RuntimeError(
                f"Device did not acknowledge read address "
                f"0x{address:02X}"
            )

        value = self.read_byte()

        # We only want one byte, so tell the device we're done.
        self.send_nack()

        self.stop()

        return value