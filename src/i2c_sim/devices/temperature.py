from i2c_sim.devices.device import I2CDevice


class TemperatureSensor(I2CDevice):
    TEMPERATURE_REGISTER = 0x00
    CONFIG_REGISTER = 0x01
    DEVICE_ID_REGISTER = 0x02

    def __init__(self, address: int = 0x48):
        super().__init__(address)

        self.registers = {
            self.TEMPERATURE_REGISTER: 25,
            self.CONFIG_REGISTER: 0x01,
            self.DEVICE_ID_REGISTER: 0x42,
        }
        

        self._register_pointer = self.TEMPERATURE_REGISTER
        self._expecting_register = True
        self._transmit_byte = 0
        self._transmit_bit_position = 7

    def reset(self) -> None:
        self.registers[self.CONFIG_REGISTER] = 0x01
        self._register_pointer = self.TEMPERATURE_REGISTER
        self._expecting_register = True

        self._transmit_byte = 0
        self._transmit_bit_position = 7

    @property
    def temperature(self) -> int:
        return self.read_register(self.TEMPERATURE_REGISTER)

    def receive_byte(self, value: int) -> None:
        if not 0 <= value <= 0xFF:
            raise ValueError("Byte must be between 0x00 and 0xFF")

        if self._expecting_register:
            self._register_pointer = value
            self._expecting_register = False
        else:
            self.write_register(self._register_pointer, value)
            self._expecting_register = True

    def prepare_transmit(self) -> None:
        self._transmit_byte = self.read_register(
            self._register_pointer
        )
        self._transmit_bit_position = 7

    def transmit_bit(self) -> int:
        bit = (
            self._transmit_byte
            >> self._transmit_bit_position
        ) & 1

        self._transmit_bit_position -= 1

        return bit

    def transmit_byte(self) -> int:
        return self.read_register(self._register_pointer)

    def prepare_read_byte(self) -> None:
        if self.bus.active_device is None:
            raise RuntimeError("No active device")

        value = self.bus.transmit_byte()

        self.bus.read_value = value