import time
from agent.rolling_window import RollingWindow 

class InterfaceState:
    def __init__(self, interface_id: str):
        self.interface_id = interface_id
        self._rolling_window = RollingWindow()
        self._last_sample_time = None
        self._last_score = 0.0
        self._status = "unknown"

    def add_sample(self, sample: dict):
        "Add a new sample to the rolling window"
        self._rolling_window.add_sample(sample)
        self._last_sample_time = time.time()

    def sample_count(self) -> int:
        "Returns the number of samples in the rolling window"
        return self._rolling_window.sample_count()

    def update(self):
        "Update score and status."
        pass

    @property
    def last_score(self) -> float:
        return self._last_score

    @property
    def status(self) -> str:
        return self._status