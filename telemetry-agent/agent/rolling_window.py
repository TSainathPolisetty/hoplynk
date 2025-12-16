import time
import collections

class RollingWindow:
    def __init__(self, window_size_seconds: int = 45):
        #Initializes a rolling window to store samples.
        self.window_size_seconds = window_size_seconds
        self._samples = collections.deque(maxlen=self.window_size_seconds)
        self._start_time = time.time()

    def add_sample(self, sample: dict):
        #Adds a new sample to the window. Currently not evicting old samples.
        #deque's maxlen handles automatic eviction of the oldest sample.
        self._samples.append(sample)

    def get_samples(self) -> list[dict]:
        #Returns all samples currently in the window."
        return list(self._samples)

    def sample_count(self) -> int:
        #Returns the number of samples in the window."
        return len(self._samples)

    def clear(self):
        #clars all samples from the window."
        self._samples.clear()

        