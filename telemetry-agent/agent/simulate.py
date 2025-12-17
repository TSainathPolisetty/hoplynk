import time
import random

# Baseline values for network metrics.
# These represent a generally healthy link 
# to simulate different real-world conditions.
BASE_RTT = 50
BASE_THROUGHPUT = 700
BASE_LOSS = 0.5
BASE_JITTER = 10


def _generate_single_sample(timestamp, interface_id, rtt, throughput, loss, jitter) -> dict:
    # Helper that returns a single telemetry sample.
    # clamp values to sensible ranges so that the simulation doesn't produce nonsense.
    return {
        "timestamp": timestamp,
        "interface_id": interface_id,
        # RTT should never be negative
        "rtt": max(1, rtt + random.uniform(-2, 2)),
        # Throughput should not dip below a usable minimum
        "throughput": max(100, throughput + random.uniform(-20, 20)),
        # Loss is expressed as a percentage (0–100)
        "loss": max(0, min(100, loss + random.uniform(-0.1, 0.1))),
        # Jitter should also never be negative
        "jitter": max(0, jitter + random.uniform(-0.5, 0.5)),
    }


def generate_scenario_A(current_time: int, total_duration: int, interface_id: str) -> dict:
    # Scenario A:
    # Mostly healthy behavior with a couple of short degradation spikes.
    # The overall score should remain high
    rtt = BASE_RTT
    throughput = BASE_THROUGHPUT
    loss = BASE_LOSS
    jitter = BASE_JITTER

    # short-lived degradation windows to mimic transient issues
    if 20 <= current_time <= 25 or 50 <= current_time <= 55:
        rtt = 120 + random.uniform(-10, 10)
        loss = 3 + random.uniform(-0.5, 0.5)
        jitter = 30 + random.uniform(-2, 2)
        throughput = 400 + random.uniform(-50, 50)

    return _generate_single_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )


def generate_scenario_B(current_time: int, total_duration: int, interface_id: str) -> dict:
    # Scenario B:
    # Starts in a degraded state, recovers to healthy,
    # and then worsens into a sustained critical condition.
    # useful for exercising the full state machine.
    rtt = BASE_RTT
    throughput = BASE_THROUGHPUT
    loss = BASE_LOSS
    jitter = BASE_JITTER

    if current_time < 15:
        # Initial degraded phase
        rtt = 150 + random.uniform(-10, 10)
        loss = 5 + random.uniform(-0.5, 0.5)
        jitter = 40 + random.uniform(-2, 2)
        throughput = 300 + random.uniform(-50, 50)

    elif 15 <= current_time < 40:
        # Recovery window – fall back to baseline values
        pass

    elif 40 <= current_time < 60:
        # Gradual slide into critical conditions
        rtt = 250 + random.uniform(-20, 20)
        loss = 10 + random.uniform(-1, 1)
        jitter = 60 + random.uniform(-5, 5)
        throughput = 150 + random.uniform(-50, 50)

    else:
        # Remain in a consistently critical state
        rtt = 250 + random.uniform(-20, 20)
        loss = 10 + random.uniform(-1, 1)
        jitter = 60 + random.uniform(-5, 5)
        throughput = 150 + random.uniform(-50, 50)

    return _generate_single_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )


def generate_scenario_C(current_time: int, total_duration: int, interface_id: str) -> dict:
    # Scenario C:
    # Permanently bad conditions.
    # imulates a link that is effectively always critical.
    rtt = 200 + random.uniform(-10, 10)
    throughput = 200 + random.uniform(-20, 20)
    loss = 8 + random.uniform(-0.5, 0.5)
    jitter = 50 + random.uniform(-2, 2)

    return _generate_single_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )
