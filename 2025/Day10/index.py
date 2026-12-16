
import re
import time
from itertools import product

import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint


INPUT_FILE = "2025/Day10/input.txt"


def parse_input(filename):
    machines = []

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            diagram = re.search(r"\[([.#]+)\]", line)
            buttons = re.findall(r"\(([^)]*)\)", line)
            joltage = re.search(r"\{([^}]*)\}", line)

            lights = diagram.group(1)

            button_sets = [
                tuple(int(x) for x in button.split(",") if x.strip())
                for button in buttons
            ]

            targets = tuple(
                int(x) for x in joltage.group(1).split(",")
            )

            machines.append({
                "lights": lights,
                "buttons": button_sets,
                "targets": targets
            })

    return machines


# ---------------------------------------------------------
# PART 1
# Minimum number of presses to configure indicator lights
# ---------------------------------------------------------

def solve_part1(machine):

    lights = machine["lights"]
    buttons = machine["buttons"]

    number_of_lights = len(lights)

    # Convert target diagram to a bitmask.
    target = 0

    for i, light in enumerate(lights):
        if light == "#":
            target |= 1 << i

    # Convert each button to a bitmask.
    button_masks = []

    for button in buttons:
        mask = 0

        for light in button:
            mask |= 1 << light

        button_masks.append(mask)

    # Dynamic programming:
    # state -> minimum number of button presses.
    dp = {0: 0}

    for mask in button_masks:

        new_dp = dict(dp)

        for state, presses in dp.items():

            new_state = state ^ mask

            new_presses = presses + 1

            if (
                new_state not in new_dp
                or new_presses < new_dp[new_state]
            ):
                new_dp[new_state] = new_presses

        dp = new_dp

    return dp.get(target, float("inf"))


# ---------------------------------------------------------
# PART 2
# Minimum number of presses to configure joltage counters
# ---------------------------------------------------------

def solve_part2(machine):

    buttons = machine["buttons"]
    targets = machine["targets"]

    number_of_counters = len(targets)
    number_of_buttons = len(buttons)

    # Create coefficient matrix.
    #
    # A[counter][button] = 1 if button affects counter.
    # Otherwise 0.

    matrix = np.zeros(
        (number_of_counters, number_of_buttons),
        dtype=float
    )

    for button_index, button in enumerate(buttons):

        for counter in button:
            matrix[counter][button_index] = 1

    target_vector = np.array(targets, dtype=float)

    # Minimize the sum of all button presses.
    objective = np.ones(number_of_buttons)

    # Every button must be pressed a non-negative integer
    # number of times.
    integrality = np.ones(number_of_buttons)

    bounds = Bounds(
        lb=np.zeros(number_of_buttons),
        ub=np.full(number_of_buttons, np.inf)
    )

    # Every counter must match its exact target.
    constraints = LinearConstraint(
        matrix,
        target_vector,
        target_vector
    )

    result = milp(
        c=objective,
        integrality=integrality,
        bounds=bounds,
        constraints=constraints,
        options={
            "disp": False
        }
    )

    if not result.success:
        raise RuntimeError(
            f"Could not solve machine: {result.message}"
        )

    # Verify the integer solution.
    presses = np.rint(result.x).astype(int)

    calculated = matrix @ presses

    if not np.array_equal(
        calculated.astype(int),
        np.array(targets, dtype=int)
    ):
        raise RuntimeError(
            "Solution verification failed."
        )

    return int(np.sum(presses))


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    start_time = time.perf_counter()

    machines = parse_input(INPUT_FILE)

    print(f"Machines loaded: {len(machines)}")
    print()

    # PART 1
    print("=" * 45)
    print("PART 1 - Indicator Lights")
    print("=" * 45)

    part1_total = 0

    for index, machine in enumerate(machines, start=1):

        result = solve_part1(machine)

        part1_total += result

        print(
            f"Machine {index:3}: {result:5} presses"
        )

    print("-" * 45)
    print(f"PART 1 ANSWER: {part1_total}")
    print()

    # PART 2
    print("=" * 45)
    print("PART 2 - Joltage Requirements")
    print("=" * 45)

    part2_total = 0

    for index, machine in enumerate(machines, start=1):

        result = solve_part2(machine)

        part2_total += result

        print(
            f"Machine {index:3}: {result:5} presses"
        )

    print("-" * 45)
    print(f"PART 2 ANSWER: {part2_total}")
    print()

    elapsed = time.perf_counter() - start_time

    print("=" * 45)
    print(f"TOTAL EXECUTION TIME: {elapsed:.3f} seconds")
    print("=" * 45)


if __name__ == "__main__":
    main()
