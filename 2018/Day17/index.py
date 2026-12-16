
import re
from pathlib import Path


INPUT_FILE = Path("2018/Day17/input.txt")


def parse_input():
    clay = set()

    with INPUT_FILE.open("r") as f:
        for line in f:
            match = re.match(
                r"(x|y)=(\d+), (x|y)=(\d+)\.\.(\d+)",
                line.strip()
            )

            if not match:
                continue

            axis1, value1, axis2, start, end = match.groups()

            value1 = int(value1)
            start = int(start)
            end = int(end)

            for value in range(start, end + 1):
                if axis1 == "x":
                    clay.add((value1, value))
                else:
                    clay.add((value, value1))

    return clay


def simulate_water(clay):
    min_y = min(y for x, y in clay)
    max_y = max(y for x, y in clay)

    flowing = set()
    settled = set()

    stack = [(500, 0)]

    def blocked(x, y):
        return (
            (x, y) in clay
            or (x, y) in settled
        )

    while stack:
        x, y = stack.pop()

        # Flow downward.
        while y <= max_y:

            if (x, y) in clay or (x, y) in settled:
                break

            flowing.add((x, y))

            # If the tile below is open, continue downward.
            if not blocked(x, y + 1):
                y += 1
                continue

            # Find the left boundary.
            left = x
            left_wall = False

            while True:
                next_x = left - 1

                if (next_x, y) in clay:
                    left_wall = True
                    break

                left = next_x
                flowing.add((left, y))

                if not blocked(left, y + 1):
                    break

            # Find the right boundary.
            right = x
            right_wall = False

            while True:
                next_x = right + 1

                if (next_x, y) in clay:
                    right_wall = True
                    break

                right = next_x
                flowing.add((right, y))

                if not blocked(right, y + 1):
                    break

            # Both sides are enclosed.
            if left_wall and right_wall:

                # Water settles across the entire row.
                for water_x in range(left, right + 1):
                    flowing.discard((water_x, y))
                    settled.add((water_x, y))

                # Continue upwards to fill the next row.
                y -= 1

            else:
                # Water spills over one or both edges.
                if not left_wall:
                    stack.append((left, y))

                if not right_wall:
                    stack.append((right, y))

                break

    # Count only tiles within the scanned Y range.
    reachable = sum(
        1 for x, y in flowing | settled
        if min_y <= y <= max_y
    )

    retained = sum(
        1 for x, y in settled
        if min_y <= y <= max_y
    )

    return reachable, retained


def main():
    clay = parse_input()

    reachable, retained = simulate_water(clay)

    print("PART 1")
    print("------------------------------")
    print(f"Tiles reached by water: {reachable}")

    print()
    print("PART 2")
    print("------------------------------")
    print(f"Tiles with settled water: {retained}")


if __name__ == "__main__":
    main()
