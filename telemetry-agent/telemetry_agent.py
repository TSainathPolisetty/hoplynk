import time
import random
from agent.interface_state import InterfaceState

def generate_fake_sample(timestamp, interface_id="eth0") -> dict:
    #Generates a fake telemetry sample with noise..
    # Base values for metrics - will fluctuate
    base_rtt = random.uniform(20, 80)
    base_throughput = random.uniform(500, 900)
    base_loss = random.uniform(0, 2)
    base_jitter = random.uniform(5, 20)
 
    # Introduce some "noise" around a threshold
    # Example: around a score threshold, RTT might fluctuate
    if random.random() < 0.3: # 30% chance for a "bad" spike/dip
        base_rtt = random.uniform(100, 150)
        base_loss = random.uniform(5, 10)
        base_jitter = random.uniform(30, 40)
        base_throughput = random.uniform(200, 400)


    return {
        "timestamp": timestamp,
        "interface_id": interface_id,
        "rtt": base_rtt + random.uniform(-5, 5), # Add small random fluctuation
        "throughput": base_throughput + random.uniform(-50, 50),
        "loss": max(0, base_loss + random.uniform(-1,1)), # loss >= 0
        "jitter": base_jitter + random.uniform(-2, 2),
    }

def main():
    print("Starting the simulation.....")
    interface = InterfaceState(interface_id="eth0")
    
    duration = 90 #seconds

    current_time = 0
    while current_time < duration:
        timestamp = time.time()
        sample = generate_fake_sample(timestamp, interface.interface_id)
        interface.add_sample(sample)

        #compute score and transition state
        interface.update()

        # Print score and status        
        print(f"[{current_time:02d}s] Interface {interface.interface_id}: "
              f"Samples={interface.sample_count()}, "
              f"Score={interface.last_score:.2f}, "
              f"Status={interface.status}")
        
        time.sleep(1)
        current_time += 1

    print("\nSimulation Finished.")
    print(f"Final Sample Count: {interface.sample_count()}")
    print(f"Final Score: {interface.last_score:.2f}")
    print(f"Final Status: {interface.status}")

if __name__ == "__main__":
    main()
    
