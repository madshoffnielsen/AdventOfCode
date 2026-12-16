
from collections import Counter


def calculate_distance(instructions):
    waypoints = "roygbv"
    current_position = 0
    total_distance = 0

    for waypoint in instructions:
        target_position = waypoints.index(waypoint)

        distance = (target_position - current_position) % 6

        if distance == 0:
            distance = 6

        total_distance += distance
        current_position = target_position

    return total_distance


def optimize_instructions(instructions):
    # Count occurrences of each waypoint
    counts = Counter(instructions)

    # Optimal order:
    # r first, followed by descending waypoint order
    order = "rvbgyo"

    optimized = "".join(
        waypoint * counts[waypoint]
        for waypoint in order
    )

    return optimized


def main():
    try:
        # Read instructions
        with open("2026/Day02/input.txt", "r") as file:
            instructions = file.read().strip().lower()

        if not instructions:
            print("Input file is empty.")
            return

        # Validate instructions
        if any(c not in "roygbv" for c in instructions):
            print("Error: Invalid waypoint in input.")
            return

        # Calculate original distance
        original_distance = calculate_distance(instructions)

        # Optimize instructions
        optimized_instructions = optimize_instructions(instructions)

        # Calculate maximum distance
        maximum_distance = calculate_distance(optimized_instructions)

        # Display results
        print(f"Original distance: {original_distance}")

        print(f"Maximum distance: {maximum_distance}")

        print("\n----------------------------")
        print(f"Distance gained: {maximum_distance - original_distance}")

    except FileNotFoundError:
        print("Error: 2026/Day02/input.txt was not found.")


if __name__ == "__main__":
    main()
