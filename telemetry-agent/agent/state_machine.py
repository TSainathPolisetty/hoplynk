class InterfaceStateMachine:
    def __init__(self):
        self.current_state = "healthy"
        self.threshold_degraded = 0.6
        self.threshold_down = 0.3

        # Hysteresis counters
        self.degrade_counter = 0
        self.down_counter = 0
        self.healthy_counter = 0

        # Hysteresis thresholds (ticks)
        self.degrade_threshold_ticks = 3
        self.down_threshold_ticks = 3
        self.healthy_threshold_ticks = 5

        # Store last transition reason
        self.last_reason = "Initial state."

    def transition(self, score: float) -> tuple[str, str]:
        old_state = self.current_state
        reason = ""

        if self.current_state == "healthy":
            if score < self.threshold_degraded:
                self.degrade_counter += 1
                if self.degrade_counter >= self.degrade_threshold_ticks:
                    self.current_state = "degraded"
                    reason = (
                        f"Score dropped below {self.threshold_degraded} "
                        f"for {self.degrade_threshold_ticks} consecutive ticks."
                    )
                    self._reset_counters()
            else:
                self.degrade_counter = 0

        elif self.current_state == "degraded":
            if score < self.threshold_down:
                self.down_counter += 1
                if self.down_counter >= self.down_threshold_ticks:
                    self.current_state = "down"
                    reason = (
                        f"Score dropped below {self.threshold_down} "
                        f"for {self.down_threshold_ticks} consecutive ticks."
                    )
                    self._reset_counters()
            elif score >= self.threshold_degraded:
                self.healthy_counter += 1
                if self.healthy_counter >= self.healthy_threshold_ticks:
                    self.current_state = "healthy"
                    reason = (
                        f"Score rose above {self.threshold_degraded} "
                        f"for {self.healthy_threshold_ticks} consecutive ticks."
                    )
                    self._reset_counters()
            else:
                self.down_counter = 0
                self.healthy_counter = 0

        elif self.current_state == "down":
            if score >= self.threshold_degraded:
                self.healthy_counter += 1
                if self.healthy_counter >= self.healthy_threshold_ticks:
                    self.current_state = "healthy"
                    reason = (
                        f"Score rose above {self.threshold_degraded} "
                        f"for {self.healthy_threshold_ticks} consecutive ticks "
                        f"(from down state)."
                    )
                    self._reset_counters()
            elif score >= self.threshold_down:
                self.degrade_counter += 1
                if self.degrade_counter >= self.degrade_threshold_ticks:
                    self.current_state = "degraded"
                    reason = (
                        f"Score rose above {self.threshold_down} "
                        f"for {self.degrade_threshold_ticks} consecutive ticks "
                        f"(from down state)."
                    )
                    self._reset_counters()
            else:
                self.degrade_counter = 0
                self.healthy_counter = 0

        if self.current_state != old_state:
            self.last_reason = reason

        return self.current_state, reason

    def _reset_counters(self):
        self.degrade_counter = 0
        self.down_counter = 0
        self.healthy_counter = 0

    def get_state(self) -> str:
        return self.current_state

    def get_last_reason(self) -> str:
        return self.last_reason
