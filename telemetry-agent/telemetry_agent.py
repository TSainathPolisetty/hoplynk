import time
import random
from agent.interface_state import InterfaceState

def generate_fake_sample(timestamp, interface_id="eth0") -> dict:
    #Generates a fake telemetry sample for demonstration.
    return {
        "timestamp": timestamp,
        "interface_id": interface_id,
        "rtt": random.uniform(10, 50),
        "throughput": random.uniform(100, 1000),
        "loss": random.uniform(0, 5),
        "jitter": random.uniform(1, 10),
    }

def main():
    print("Starting the simulation.....")
    interface = InterfaceState(interface_id="eth0")
    start_time = time.time()
    duration = 60 #seconds

    current_time = 0
    while current_time < duration:
        timestamp = time.time()
        sample = generate_fake_sample(timestamp, interface.interface_id)
        interface.add_sample(sample)

        print(f"[{current_time:02d}s] Interface {interface.interface_id}: Sample Count = {interface.sample_count()}")

        time.sleep(1)
        current_time += 1

    print("\nSimulation Finished.")
    print(f"Final Sample Count: {interface.sample_count()}")

if __name__ == "__main__":
    main()
    
