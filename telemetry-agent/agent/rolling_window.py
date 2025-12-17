import time
import collections

class RollingWindow:
    def __init__(self, window_size_seconds: int = 45):
        #Initializes a rolling window to store samples.
        self.window_size_seconds = window_size_seconds
        self.maxlen = window_size_seconds * 2  # A reasonable upper limit
        self._samples = collections.deque(maxlen=self.maxlen)
        self._start_time = time.time()

    def add_sample(self, sample: dict):
        #Adds a new sample to the window, handling out-of-order samples.
        now = time.time()
        
        # 1. Evict old samples
        while self._samples and (now - self._samples[0]['timestamp']) > self.window_size_seconds:
            self._samples.popleft()

        # 2. Handle new sample
        sample_timestamp = sample.get('timestamp', now)

        # Discard sample if it's older than the window
        if (now - sample_timestamp) > self.window_size_seconds:
            print(f"[!] Discarding late sample for {sample.get('interface_id', 'N/A')} "
                  f"(timestamp: {sample_timestamp:.2f})")
            return

        # If window is empty or sample is newer than the newest
        if not self._samples or sample_timestamp >= self._samples[-1]['timestamp']:
            self._samples.append(sample)
        else:
            # Insert in sorted order (less efficient, but required for out-of-order)
            for i in range(len(self._samples)):
                if sample_timestamp < self._samples[i]['timestamp']:
                    self._samples.insert(i, sample)
                    break
        
        # 3. Ensure maxlen is respected if overflow occurs after insertion
        while len(self._samples) > self.maxlen:
            self._samples.popleft()

    def get_samples(self) -> list[dict]:
        #Returns all samples currently in the window."
        return list(self._samples)

    def sample_count(self) -> int:
        #Returns the number of samples in the window."
        return len(self._samples)

    def clear(self):
        #clars all samples from the window."
        self._samples.clear()

        