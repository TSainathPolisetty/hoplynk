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

### Failure Handling

- Missing samples are safely skipped
- Extreme values are clamped before scoring
- Empty rolling windows return a safe score of 0.0
- State changes only occur after sustained evidence

### Tests

Tests focus on system behavior rather than single-sample correctness:

- Rolling window eviction and bounded memory
- Hysteresis preventing flapping
- End-to-end stability under noisy conditions (Scenario B)