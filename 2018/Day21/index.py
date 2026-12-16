
from pathlib import Path


INPUT_FILE = Path("2018/Day21/input.txt")

# Constants extracted from this puzzle's program.
OR_MASK = 65536
INITIAL_VALUE = 6663054
BYTE_MASK = 255
VALUE_MASK = 16777215
MULTIPLIER = 65899


def generate_values():
    """
    Generate the values compared against register 0.

    Optimizes the original program's division loop:
        r2 = r2 // 256

    Instead of executing hundreds of individual instructions.
    """

    previous = 0

    while True:
        r2 = previous | OR_MASK
        value = INITIAL_VALUE

        while True:
            value = (value + (r2 & BYTE_MASK)) & VALUE_MASK
            value = (value * MULTIPLIER) & VALUE_MASK

            if r2 < 256:
                break

            r2 //= 256

        yield value
        previous = value


def solve():
    # Verify that the expected input file exists.
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    values_seen = set()

    part1 = None
    part2 = None
    comparison_count = 0

    for value in generate_values():

        comparison_count += 1

        # Part 1: First value compared against register 0.
        if part1 is None:
            part1 = value

        # Part 2: Stop when a comparison value repeats.
        if value in values_seen:
            break

        values_seen.add(value)

        # The last unique value is the answer.
        part2 = value

    print("Advent of Code 2018 - Day 21")
    print("--------------------------------")
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")
    print("--------------------------------")
    print(f"Unique values: {len(values_seen):,}")
    print(f"Total comparisons: {comparison_count:,}")


if __name__ == "__main__":
    solve()
