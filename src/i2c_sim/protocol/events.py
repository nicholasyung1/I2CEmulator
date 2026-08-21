from enum import Enum


class I2CEvent(Enum):
    START = 0
    STOP = 1
    BYTE_RECEIVED = 2
    BYTE_REQUESTED = 3