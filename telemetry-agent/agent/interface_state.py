import time
from agent.rolling_window import RollingWindow
from agent.state_machine import InterfaceStateMachine
from agent.scorer import HealthScorer

class InterfaceState:
    def __init__(self, interface_id: str):
        self.interface_id = interface_id
        self._rolling_window = RollingWindow()
        self._last_sample_time = None
        self._scorer = HealthScorer()
        self._state_machine = InterfaceStateMachine()

        # Updated by state machine
        self._status = self._state_machine.get_state()
        self._last_score = 0.0
        self.all_scores = []
        self._last_transition_reason = ""

    def add_sample(self, sample: dict):
        self._rolling_window.add_sample(sample)
        self._last_sample_time = time.time()

    def sample_count(self) -> int:
        return self._rolling_window.sample_count()

    def update(self):
        samples = self._rolling_window.get_samples()
        if samples:
            self._last_score = self._scorer.compute_score(samples)
            self.all_scores.append(self._last_score)

            new_status, transition_reason = self._state_machine.transition(self._last_score)
            if new_status != self._status and transition_reason:
                self._last_transition_reason = transition_reason
            self._status = new_status

    @property
    def last_score(self) -> float:
        return self._last_score

    @property
    def status(self) -> str:
        return self._status

    @property
    def last_transition_reason(self) -> str:
        return self._last_transition_reason
