class InterfaceStateMachine:
    def __init__(self):
        self.current_state = "healthy"
        self.threshold_degraded = 0.6
        self.threshold_critical = 0.3

    def transition(self, score: float) -> str:
        # Transitions the state based on the provided score.

        if score >= self.threshold_degraded:
            self.current_state = "healthy"
        elif score >= self.threshold_critical:
            self.current_state = "degraded"
        else:
            self.current_state = "critical"
        return self.current_state

    def get_state(self) -> str:
        #Return the current stat of theinterface
        return self.current_state