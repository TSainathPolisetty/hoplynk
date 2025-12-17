import unittest
import time
from agent.rolling_window import RollingWindow


class TestRollingWindow(unittest.TestCase):
    def test_bounded_memory_and_eviction(self):
        window_size = 5  # seconds
        window = RollingWindow(window_size_seconds=window_size)

        # Add more samples than the window size
        for i in range(window_size + 5):  # Add 10 samples for a 5-second window
            window.add_sample(
                {
                    "timestamp": time.time() - (window_size + 5 - 1 - i),
                    "value": i,
                }
            )
            time.sleep(0.01)  # Simulate time passing

        # Check if the number of samples is capped
        self.assertEqual(window.sample_count(), window_size)

        # Check if older samples have been evicted
        samples = window.get_samples()
        self.assertGreaterEqual(samples[0]["value"], 5)
