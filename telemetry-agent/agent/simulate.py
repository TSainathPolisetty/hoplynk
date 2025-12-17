import time
import random

# Base values for network metrics to ensure samples are within reasonable ranges
BASE_RTT = 50
BASE_THROUGHPUT = 700
BASE_LOSS = 0.5
BASE_JITTER = 10


def _generate_single_sample(timestamp, interface_id, rtt, throughput, loss, jitter) -> dict:
    # Helper that returns a single telemetry sample.
    return {
        "timestamp": timestamp,
        "interface_id": interface_id,
        "rtt": max(1, rtt + random.uniform(-2, 2)),
        "throughput": max(10, throughput + random.uniform(-20, 20)),
        "loss": max(0.0, min(30.0, loss + random.uniform(-0.1, 0.1))),
        "jitter": max(0, jitter + random.uniform(-0.5, 0.5)),
    }


def _generate_imperfect_sample(timestamp, interface_id, rtt, throughput, loss, jitter) -> dict:
    # 5% chance of missing sample
    if random.random() < 0.05:
        return None

    # 2% chance of out-of-order sample
    if random.random() < 0.02:
        timestamp -= random.uniform(1, 5)

    return _generate_single_sample(timestamp, interface_id, rtt, throughput, loss, jitter)


# --- Scenario A: Gradual Degradation + Recovery ---
def generate_scenario_A(current_time: int, total_duration: int, interface_id: str) -> dict:
    
    # Scenario A: Gradual Degradation + Recovery
    # - eth0 stays strong and stable.
    # - wifi0 gradually degrades over ~40 seconds, then recovers.
    # - lte0 is moderate but stable.
    # - sat0 is high latency but consistent.
    
    rtt, throughput, loss, jitter = BASE_RTT, BASE_THROUGHPUT, BASE_LOSS, BASE_JITTER

    if interface_id == "eth0":
        rtt = 30 + random.uniform(-5, 5)
        throughput = 180 + random.uniform(-10, 10)
        loss = 0.1 + random.uniform(-0.05, 0.05)
        jitter = 5 + random.uniform(-1, 1)

    elif interface_id == "wifi0":
        if 10 <= current_time <= 50:
            degrade_progress = (current_time - 10) / 40.0
            rtt = 50 + (degrade_progress * 400) + random.uniform(-10, 10)
            throughput = 150 - (degrade_progress * 100) + random.uniform(-5, 5)
            loss = 0.5 + (degrade_progress * 10) + random.uniform(-0.5, 0.5)
            jitter = 10 + (degrade_progress * 50) + random.uniform(-2, 2)
        elif 50 < current_time <= 90:
            recovery_progress = (current_time - 50) / 40.0
            rtt = (450 - (recovery_progress * 420)) + random.uniform(-10, 10)
            throughput = (50 + (recovery_progress * 130)) + random.uniform(-5, 5)
            loss = (10.5 - (recovery_progress * 10)) + random.uniform(-0.5, 0.5)
            jitter = (60 - (recovery_progress * 55)) + random.uniform(-2, 2)
        else:
            rtt = 30 + random.uniform(-5, 5)
            throughput = 180 + random.uniform(-10, 10)
            loss = 0.1 + random.uniform(-0.05, 0.05)
            jitter = 5 + random.uniform(-1, 1)

    elif interface_id == "lte0":
        rtt = 80 + random.uniform(-10, 10)
        throughput = 100 + random.uniform(-10, 10)
        loss = 1.0 + random.uniform(-0.2, 0.2)
        jitter = 15 + random.uniform(-2, 2)

    elif interface_id == "sat0":
        rtt = 600 + random.uniform(-20, 20)
        throughput = 50 + random.uniform(-5, 5)
        loss = 2.0 + random.uniform(-0.5, 0.5)
        jitter = 40 + random.uniform(-5, 5)

    return _generate_imperfect_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )


# --- Scenario B: Noisy Spikes (Flap Trap) ---
def generate_scenario_B(current_time: int, total_duration: int, interface_id: str) -> dict:
    
    # Scenario B: Noisy Spikes (Flap Trap)
    #- wifi0 experiences short 3–5 second spikes of RTT/loss every ~15 seconds.
    #- eth0 stable.
    #- lte0 mild noise.
    #- sat0 stable high RTT.
    
    rtt, throughput, loss, jitter = BASE_RTT, BASE_THROUGHPUT, BASE_LOSS, BASE_JITTER

    if interface_id == "eth0":
        rtt = 30 + random.uniform(-5, 5)
        throughput = 180 + random.uniform(-10, 10)
        loss = 0.1 + random.uniform(-0.05, 0.05)
        jitter = 5 + random.uniform(-1, 1)

    elif interface_id == "wifi0":
        spike_interval = 15
        spike_duration = 4

        if (current_time % spike_interval) < spike_duration:
            rtt = 250 + random.uniform(-20, 20)
            throughput = 80 + random.uniform(-10, 10)
            loss = 8 + random.uniform(-1, 1)
            jitter = 50 + random.uniform(-5, 5)
        else:
            rtt = 40 + random.uniform(-5, 5)
            throughput = 160 + random.uniform(-10, 10)
            loss = 0.3 + random.uniform(-0.1, 0.1)
            jitter = 8 + random.uniform(-1, 1)

    elif interface_id == "lte0":
        rtt = 100 + random.uniform(-15, 15)
        throughput = 90 + random.uniform(-10, 10)
        loss = 1.5 + random.uniform(-0.5, 0.5)
        jitter = 20 + random.uniform(-3, 3)

    elif interface_id == "sat0":
        rtt = 650 + random.uniform(-25, 25)
        throughput = 40 + random.uniform(-5, 5)
        loss = 3.0 + random.uniform(-0.5, 0.5)
        jitter = 45 + random.uniform(-5, 5)

    return _generate_imperfect_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )


# --- Scenario C: Misleading Throughput ---
def generate_scenario_C(current_time: int, total_duration: int, interface_id: str) -> dict:
    
    # Scenario C: Misleading Throughput
    # - lte0 maintains high throughput but suffers sustained 8–12% loss and high jitter.
    # - wifi0 has lower throughput but low loss/jitter.
    # - sat0 has moderate throughput, very high RTT, low loss.
    # - eth0 strong.
    
    rtt, throughput, loss, jitter = BASE_RTT, BASE_THROUGHPUT, BASE_LOSS, BASE_JITTER

    if interface_id == "eth0":
        rtt = 25 + random.uniform(-5, 5)
        throughput = 190 + random.uniform(-10, 10)
        loss = 0.1 + random.uniform(-0.05, 0.05)
        jitter = 4 + random.uniform(-1, 1)

    elif interface_id == "wifi0":
        rtt = 40 + random.uniform(-5, 5)
        throughput = 90 + random.uniform(-10, 10)
        loss = 0.5 + random.uniform(-0.1, 0.1)
        jitter = 10 + random.uniform(-2, 2)

    elif interface_id == "lte0":
        rtt = 70 + random.uniform(-10, 10)
        throughput = 170 + random.uniform(-10, 10)
        loss = 10 + random.uniform(-2, 2)
        jitter = 60 + random.uniform(-5, 5)

    elif interface_id == "sat0":
        rtt = 750 + random.uniform(-20, 20)
        throughput = 70 + random.uniform(-10, 10)
        loss = 1.0 + random.uniform(-0.2, 0.2)
        jitter = 30 + random.uniform(-3, 3)

    return _generate_imperfect_sample(
        time.time(), interface_id, rtt, throughput, loss, jitter
    )
