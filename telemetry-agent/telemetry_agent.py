import time
import random
import argparse
import statistics
from agent.interface_state import InterfaceState
from agent.simulate import generate_scenario_A, generate_scenario_B, generate_scenario_C

SCENARIO_MAP = {
    'A' : generate_scenario_A,
    'B' : generate_scenario_B,
    'C' : generate_scenario_C
}

def run_simulation(scenario_func, duration: int):
    #Run a telemetry simulation 
    print(f"Starting Telemetry Agent Simulation (Scenario: {scenario_func.__name__})...")

    interface = InterfaceState(interface_id="eth0")
    state_changes = 0
    previous_status = interface.status

    current_time = 0
    while current_time < duration:
        sample = scenario_func(current_time, duration, interface.interface_id)
        interface.add_sample(sample)
        interface.update()

        if interface.status != previous_status:
            state_changes += 1
            previous_status = interface.status

        print(
            f"[{current_time:02d}s] Interface {interface.interface_id}: "
            f"Score={interface.last_score:.2f}, "
            f"Status={interface.status}"
        )

        time.sleep(1)
        current_time += 1

    # End-of-run summary
    print("\n--- End-of-Run Summary ---")
    print(f"Simulation duration: {duration} seconds")
    print(f"Final Status: {interface.status}")

    if interface.all_scores:
        avg_score = statistics.mean(interface.all_scores)
        max_score = max(interface.all_scores)
        min_score = min(interface.all_scores)

        print(f"Average Health Score: {avg_score:.2f}")
        print(f"Peak Health Score: {max_score:.2f}")
        print(f"Lowest Health Score: {min_score:.2f}")

    print(f"Total State Changes: {state_changes}")
    print("--- End of Summary ---\n")

def main():
    # CLI arg parsing
    parser = argparse.ArgumentParser(description="Telemetry Agent Simulator")
    subparsers = parser.add_subparsers(dest='command', required=True)

    run_parser = subparsers.add_parser('run', help="Run a simulation scenario.")
    run_parser.add_argument(
        '--scenario',
        choices=SCENARIO_MAP.keys(),
        required=True,
        help="simulation scenario to run (A, B, or C)."
    )

    args = parser.parse_args()

    if args.command == 'run':
        scenario_func = SCENARIO_MAP[args.scenario]
        run_simulation(scenario_func=scenario_func, duration=90)


if __name__ == "__main__":
    main()   
