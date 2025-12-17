import unittest
from agent.state_machine import InterfaceStateMachine


class TestHysteresis(unittest.TestCase):
    def test_alternating_scores_do_not_cause_flapping(self):
        sm = InterfaceStateMachine()
        sm.threshold_degraded = 0.6
        sm.threshold_down = 0.3
        sm.degrade_threshold_ticks = 3
        sm.healthy_threshold_ticks = 3 
        sm.down_threshold_ticks = 3

        # Start healthy
        self.assertEqual(sm.get_state(), "healthy")

        # Fluctuate just below and above degraded threshold
        for _ in range(2):  # Two cycles
            sm.transition(0.59)
            self.assertEqual(
                sm.get_state(),
                "healthy",
                "Should remain healthy due to hysteresis",
            )
            sm.transition(0.61)
            self.assertEqual(
                sm.get_state(),
                "healthy",
                "Should remain healthy due to hysteresis",
            )

        # Consistently below degraded to trigger transition
        for _ in range(sm.degrade_threshold_ticks):
            sm.transition(0.55)
        self.assertEqual(
            sm.get_state(),
            "degraded",
            "Should transition to degraded",
        )

        # Fluctuate just below and above critical threshold from degraded
        sm._reset_counters()
        for _ in range(2):
            sm.transition(0.29)  # Below critical
            self.assertEqual(
                sm.get_state(),
                "degraded",
                "Should remain degraded due to hysteresis",
            )
            sm.transition(0.31)  # Above critical
            self.assertEqual(
                sm.get_state(),
                "degraded",
                "Should remain degraded due to hysteresis",
            )

        # Consistently below down to trigger down state
        for _ in range(sm.down_threshold_ticks):
            sm.transition(0.25)
        self.assertEqual(
            sm.get_state(),
            "down",
            "Should transition to down",
        )

        # Fluctuate just above degraded threshold from down
        sm._reset_counters()
        for _ in range(2):
            sm.transition(0.61)  # Score in healthy range
            self.assertEqual(
                sm.get_state(),
                "down",
                "Should remain down due to hysteresis during recovery",
            )

        # Consistently healthy score to trigger recovery
        for _ in range(sm.healthy_threshold_ticks):
            sm.transition(0.70)
        self.assertEqual(
            sm.get_state(),
            "healthy",
            "Should recover to healthy",
        )
