from i2c_sim.bus.signals import SignalState

class Line:
    """
    models the pull-up resistor that makes the line HIGH
    """
    def __init__(self):
        self._drivers = set()

    @property
    def state(self) -> SignalState:
        if self._drivers:
            return SignalState.LOW

        return SignalState.HIGH

    def pull_low(self, driver: object) -> None:
        self._drivers.add(driver)

    def release(self, driver: object) -> None:
        self._drivers.discard(driver)