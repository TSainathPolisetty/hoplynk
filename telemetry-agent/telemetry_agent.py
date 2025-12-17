import time
import argparse
import statistics
from collections import OrderedDict

from agent.interface_state import InterfaceState
from agent.simulate import generate_scenario_A, generate_scenario_B, generate_scenario_C

SCENARIO_MAP = {
    'A': generate_scenario_A,
    'B': generate_scenario_B,
    'C': generate_scenario_C,
}

INTERFACES = ["eth0", "wifi0", "lte0", "sat0"]


def run_simulation(scenario_func, duration: int, scoring_strategy: str): # Added scoring_strategy parameter
    """Run a telemetry simulation for multiple interfaces."""
    print(f"Starting Telemetry Agent Simulation (Scenario: {scenario_func.__name__}, Strategy: {scoring_strategy})...")

    # Initialize interfaces, passing the scoring_strategy
    interfaces = OrderedDict((name, InterfaceState(name, scoring_strategy=scoring_strategy)) for name in INTERFACES) # MODIFIED LINE
    previous_statuses = {name: interfaces[name].status for name in INTERFACES}

    for current_time in range(duration):
        print(f"[{current_time:02d}s]")

        for name, interface in interfaces.items():
            sample = scenario_func(current_time, duration, name)

            if sample is None:
                continue

            interface.add_sample(sample)
            # interface.update(current_time) # This line is commented out for now as per the user's request.

            # Status transition logging with reason
            if interface.status != previous_statuses[name]:
                print(
                    f"    [!] Status Change: {name} is now {interface.status} "
                    f"(Score: {interface.last_score:.2f}). "
                    f"Reason: {interface.last_transition_reason}"
                )
                previous_statuses[name] = interface.status

            print(
                f"    - {name:<5}: Score={interface.last_score:.2f}, "
                f"Status={interface.status}"
            )

        time.sleep(1)

    print("\n--- End-of-Run Summary ---")

    avg_scores = {
        name: statistics.mean(interface.all_scores) if interface.all_scores else 0.0
        for name, interface in interfaces.items()
    }

    ranked_interfaces = sorted(avg_scores.items(), key=lambda item: item[1], reverse=True)

    print("Interface Ranking (by Average Score):")
    for i, (name, avg_score) in enumerate(ranked_interfaces, start=1):
        print(f"  {i}. {name:<5}: {avg_score:.2f}")

    print("\n--- End of Summary ---\\n")


def main():
    parser = argparse.ArgumentParser(description="Telemetry Agent Simulator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run a simulation scenario.")
    run_parser.add_argument(
        "--scenario",
        choices=SCENARIO_MAP.keys(),
        required=True,
        help="simulation scenario to run (A, B, or C)."
    )
    run_parser.add_argument( # ADDED ARGUMENT
        "--scoring-strategy",
        choices=["simple", "ewma"],
        default="simple",
        help="Scoring strategy to use (simple or ewma). Defaults to simple."
    )

    args = parser.parse_args()

    if args.command == "run":
        scenario_func = SCENARIO_MAP[args.scenario]
        # Pass the scoring_strategy to run_simulation
        run_simulation(scenario_func=scenario_func, duration=90, scoring_strategy=args.scoring_strategy) # MODIFIED LINE


if __name__ == "__main__":
    main()