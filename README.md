# Hoplynk Embedded Engineer Work Sample  
## Telemetry + Health Scoring Agent

This project implements a lightweight, on-device telemetry agent that monitors network interface perfomance, computes a health score, and assigns stable interface statuses for routing and weighting decisions on an edge device.

---

## Overview

The agent simulates four network interfaces (`eth0`, `wifi0`, `lte0`, `sat0`) running at 1 Hz (one sample per second per interface). For each interface, it:

- Maintains a rolling 45-second window of metrics  
- Computes a normalized health score in the range `[0.0, 1.0]`  
- Assigns a stable status (`healthy`, `degraded`, `down`) using hysteresis to avoid flapping  

Three deterministic scenarios are used to test gradual degradation, noisy spikes, and misleading metrics.

---

## Structure

The code is broken down into small, focused components:

- **`telemetry_agent.py`**  
  CLI entry point. Runs simulations, feeds samples to interfaces, prints live output and a final summary.

- **`agent/interface_state.py`**  
  Owns the state of a single interface. Combines the rolling window, scorer, and state machine logic.

- **`agent/rolling_window.py`**  
  Bounded 45-second rolling window that manages eviction of old samples based on timestamp.

- **`agent/scorer.py`**  
  Computes a health score by normalizing and weighting RTT, throughput, loss, and jitter.

- **`agent/state_machine.py`**  
  Implements hysteresis-based transitions between `healthy`, `degraded`, and `down`.

- **`agent/simulate.py`**  
  Deterministic generators for Scenarios A, B, and C.

---

## Running the Agent

```bash
python telemetry_agent.py run --scenario A
python telemetry_agent.py run --scenario B
python telemetry_agent.py run --scenario C
```

Each run lasts 90 seconds and prints:

- Per-interface score and status every second
- Logs for status transitions (including the reason)
- A final ranking by average health score

## Scoring and Stability

### Scoring

Metrics are normalized to `[0.0, 1.0]` using realistic operating ranges:

- Throughput: 0–200 Mbps (higher is better)
- RTT: 10–800 ms (lower is better)
- Packet loss: 0–30% (lower is better)
- Jitter: 0–200 ms (lower is better)

The final score is a weighted sum, with throughput and RTT weighted most heavily since they usually impact user experiance the most.

### Hysteresis

To prevent flapping under noisy inputs:

- 3 consecutive bad samples are required to degrade
- 5 consecutive good samples are required to recover
- Recovery is intentionally slower than degradation to favor stability

### State Diagram

*   **healthy -> degraded:** if `score < 0.6` for `3` consecutive ticks.
*   **degraded -> down:** if `score < 0.3` for `3` consecutive ticks.
*   **degraded -> healthy:** if `score >= 0.6` for `5` consecutive ticks.
*   **down -> degraded:** if `score >= 0.3` for `3` consecutive ticks.
*   **down -> healthy:** if `score >= 0.6` for `5` consecutive ticks.

### Failure Handling

- Missing samples are safely skipped
- Extreme values are clamped before scoring
- Empty rolling windows return a safe score of 0.0
- State changes only occur after sustained evidence

### Production Considerations

*   **Configuration:** The thresholds, weights, and other parameters should be configurable, possibly via a configuration file or environment variables, instead of being hardcoded.
*   **Logging:** The agent should use a proper logging framework (like `logging` in Python) to log messages to a file with different log levels (INFO, WARNING, ERROR).
*   **Concurrency:** In a real-world scenario, the agent would likely be running in a multi-threaded or asynchronous environment to handle multiple interfaces concurrently without blocking.
*   **Persistence:** The agent's state (like the rolling window data and the current state of each interface) could be persisted to disk periodically. This would allow the agent to resume its operation from where it left off after a restart.
*   **Error Handling:** More robust error handling should be implemented to handle unexpected errors, like invalid data from the interfaces.
*   **Watchdogs:** A watchdog timer could be used to monitor the health of the agent itself. If the agent becomes unresponsive, the watchdog could restart it.
*   **Resource Management:** The agent should be designed to be mindful of resource consumption (CPU, memory), especially on an embedded device.
*   **IPC/RPC:** Instead of just printing to stdout, the agent should expose its data through a more robust mechanism like an HTTP API, a Unix domain socket, or a message bus (like D-Bus or ZeroMQ) for other services to consume.

### Tests

Tests focus on system behavior rather than single-sample correctness:

- Rolling window eviction and bounded memory
- Hysteresis preventing flapping
- End-to-end stability under noisy conditions (Scenario B)