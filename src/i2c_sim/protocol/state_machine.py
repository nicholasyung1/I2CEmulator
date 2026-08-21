from enum import Enum


class I2CState(Enum):
    IDLE = 0        # nothing happening
    ADDRESS = 1     # Addressing a device
    WRITE = 2       # Sending data
    READ = 3        # Receiving data