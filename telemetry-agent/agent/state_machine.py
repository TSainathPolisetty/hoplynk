class InterfaceStateMachine:
    def __init__(self):
        self.current_state = "healthy"
        self.threshold_degraded = 0.6 # Score below this should be degraeded
        self.threshold_critical = 0.3 # score below this should be critical

        #Hysteresis 
        self.degrade_counter = 0
        self.critical_counter = 0
        self.healthy_counter = 0

        # Ticks
        self.degrade_threshold_ticks = 3
        self.critical_threshold_ticks = 3
        self.healthy_threshold_ticks = 5 # Longer to recover to healthy

    def transition(self, score: float) -> str:
        # Transitions the state based on the provided score with hysteresis.
    
        if self.current_state == "healthy":
            if score < self.threshold_degraded:
                self.degrade_counter += 1
                if self.degrade_counter >= self.degrade_threshold_ticks:
                    self.current_state = "degraded"
                    self._reset_counters()  # Reset all counters on state change
            else:
                self.degrade_counter = 0  # Reset if conditions improve

        elif self.current_state == "degraded":
            if score < self.threshold_critical:
                self.critical_counter += 1
                if self.critical_counter >= self.critical_threshold_ticks:
                    self.current_state = "critical"
                    self._reset_counters()
            elif score >= self.threshold_degraded:  # Condition to become healthy
                self.healthy_counter += 1
                if self.healthy_counter >= self.healthy_threshold_ticks:
                    self.current_state = "healthy"
                    self._reset_counters()
            else:  # Score is still in degraded range, reset counters
                self.critical_counter = 0
                self.healthy_counter = 0

        elif self.current_state == "critical":
            if score >= self.threshold_degraded:  # Directly to healthy if score is high enough
                self.healthy_counter += 1
                if self.healthy_counter >= self.healthy_threshold_ticks:
                    self.current_state = "healthy"
                    self._reset_counters()
            elif score >= self.threshold_critical:  # Improve to degraded
                # Re-using degrade_counter to count towards transition to degraded
                self.degrade_counter += 1
                if self.degrade_counter >= self.degrade_threshold_ticks:
                    self.current_state = "degraded"
                    self._reset_counters()
            else:  # Still critical, reset counters for improvement
                self.degrade_counter = 0
                self.healthy_counter = 0

        return self.current_state


    def _reset_counters(self):
        # Resets all hysteresis counters
        self.degrade_counter = 0
        self.critical_counter = 0
        self.healthy_counter = 0


    def get_state(self) -> str:
        #Returns the current state of the interface
        return self.current_state
