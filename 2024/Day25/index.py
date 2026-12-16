
from pathlib import Path


INPUT_FILE = Path("2024/Day25/input.txt")
MAX_HEIGHT = 5


def parse_schematics(lines):
    locks = []
    keys = []

    schematics = [
        block.splitlines()
        for block in "\n".join(lines).strip().split("\n\n")
        if block.strip()
    ]

    for schematic in schematics:
        heights = []

        for column in range(len(schematic[0])):
            height = sum(
                1
                for row in schematic
                if row[column] == "#"
            )

            # Exclude the solid boundary row.
            heights.append(height - 1)

        if schematic[0].count("#") == len(schematic[0]):
            locks.append(heights)
        else:
            keys.append(heights)

    return locks, keys


def fits(lock, key):
    return all(
        lock_height + key_height <= MAX_HEIGHT
        for lock_height, key_height in zip(lock, key)
    )


def solve():
    lines = INPUT_FILE.read_text().splitlines()

    locks, keys = parse_schematics(lines)

    fitting_pairs = sum(
        1
        for lock in locks
        for key in keys
        if fits(lock, key)
    )

    print(f"Part 1: {fitting_pairs}")


if __name__ == "__main__":
    solve()
