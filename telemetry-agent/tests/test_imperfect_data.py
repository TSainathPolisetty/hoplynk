import unittest
import time
from agent.rolling_window import RollingWindow

class TestImperfectData(unittest.TestCase):
    def test_out_of_order_samples(self):
        window = RollingWindow(window_size_seconds=5)
        now = time.time()
        
        # Add a sample
        window.add_sample({"timestamp": now, "value": 1})
        self.assertEqual(window.sample_count(), 1)

        # Add an out-of-order sample that is within the window
        window.add_sample({"timestamp": now - 2, "value": 0})
        self.assertEqual(window.sample_count(), 2)
        samples = window.get_samples()
        self.assertEqual(samples[0]["value"], 0)
        self.assertEqual(samples[1]["value"], 1)

        # Add an out-of-order sample that is outside the window
        window.add_sample({"timestamp": now - 6, "value": -1})
        self.assertEqual(window.sample_count(), 2)

if __name__ == '__main__':
    unittest.main()
