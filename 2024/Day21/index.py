
from functools import lru_cache

INPUT_FILE = "2024/Day21/input.txt"

NUMERIC_KEYPAD = {
    "7": (0, 0), "8": (0, 1), "9": (0, 2),
    "4": (1, 0), "5": (1, 1), "6": (1, 2),
    "1": (2, 0), "2": (2, 1), "3": (2, 2),
    "0": (3, 1), "A": (3, 2)
}

DIRECTIONAL_KEYPAD = {
    "^": (0, 1), "A": (0, 2),
    "<": (1, 0), "v": (1, 1), ">": (1, 2)
}

MOVES = {
    "^": (-1, 0),
    "v": (1, 0),
    "<": (0, -1),
    ">": (0, 1)
}


def get_valid_paths(keypad):
    """
    Generate all shortest valid movement sequences
    between every pair of keys on a keypad.
    """

    positions = {pos: key for key, pos in keypad.items()}
    paths = {}

    for start_key, start_pos in keypad.items():
        for end_key, end_pos in keypad.items():

            queue = [(start_pos, "")]
            shortest_paths = []
            shortest_length = None

            while queue:
                pos, path = queue.pop(0)

                if shortest_length is not None and len(path) > shortest_length:
                    continue

                if pos == end_pos:
                    shortest_length = len(path)
                    shortest_paths.append(path)
                    continue

                for direction, (dr, dc) in MOVES.items():
                    new_pos = (pos[0] + dr, pos[1] + dc)

                    if new_pos not in positions:
                        continue

                    new_path = path + direction

                    if shortest_length is None or len(new_path) <= shortest_length:
                        queue.append((new_pos, new_path))

            paths[(start_key, end_key)] = shortest_paths

    return paths


NUMERIC_PATHS = get_valid_paths(NUMERIC_KEYPAD)
DIRECTIONAL_PATHS = get_valid_paths(DIRECTIONAL_KEYPAD)


@lru_cache(maxsize=None)
def directional_cost(start, end, depth):
    """
    Minimum number of physical key presses required
    to move from start to end on a directional keypad.

    depth = 0: directly controlled keypad.
    depth > 0: controlled through additional robots.
    """

    possible_paths = DIRECTIONAL_PATHS[(start, end)]

    if depth == 0:
        return min(len(path) + 1 for path in possible_paths)

    best = float("inf")

    for path in possible_paths:
        sequence = path + "A"

        total = 0
        previous = "A"

        for key in sequence:
            total += directional_cost(previous, key, depth - 1)
            previous = key

        best = min(best, total)

    return best


def numeric_code_cost(code, directional_robots):
    """
    Calculate the minimum number of physical key presses
    required to type a numeric code.
    """

    total = 0
    previous = "A"

    for key in code:
        possible_paths = NUMERIC_PATHS[(previous, key)]

        best = float("inf")

        for path in possible_paths:
            sequence = path + "A"

            cost = 0
            directional_previous = "A"

            for direction in sequence:
                cost += directional_cost(
                    directional_previous,
                    direction,
                    directional_robots - 1
                )
                directional_previous = direction

            best = min(best, cost)

        total += best
        previous = key

    return total


def solve(codes, directional_robots):
    total_complexity = 0

    print(f"\nDirectional robots: {directional_robots}")
    print("-" * 45)

    for code in codes:
        length = numeric_code_cost(code, directional_robots)
        numeric_value = int(code[:-1])

        complexity = length * numeric_value
        total_complexity += complexity

        print(
            f"{code}: length={length}, "
            f"value={numeric_value}, "
            f"complexity={complexity}"
        )

    print("-" * 45)
    print(f"Total complexity: {total_complexity}")

    return total_complexity


def main():
    with open(INPUT_FILE, "r") as file:
        codes = [
            line.strip()
            for line in file
            if line.strip()
        ]

    # Part 1: Two directional robots
    part1 = solve(codes, 2)

    # Part 2: Twenty-five directional robots
    part2 = solve(codes, 25)

    print("\nFinal results")
    print("=" * 45)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
