
import re
from collections import Counter
from math import prod, lcm


INPUT_FILE = "2024/Day14/input.txt"

WIDTH = 101
HEIGHT = 103

SECONDS = 100


def read_robots(filename):
    robots = []

    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            match = re.match(
                r"p=(-?\d+),(-?\d+)\s+v=(-?\d+),(-?\d+)",
                line.strip()
            )

            if match:
                x, y, vx, vy = map(int, match.groups())

                robots.append({
                    "x": x,
                    "y": y,
                    "vx": vx,
                    "vy": vy
                })

    return robots


def calculate_positions(robots, seconds):
    positions = []

    for robot in robots:
        x = (robot["x"] + robot["vx"] * seconds) % WIDTH
        y = (robot["y"] + robot["vy"] * seconds) % HEIGHT

        positions.append((x, y))

    return positions


# --------------------------------------------------
# PART 1
# --------------------------------------------------

def calculate_safety_factor(positions):
    middle_x = WIDTH // 2
    middle_y = HEIGHT // 2

    quadrants = [0, 0, 0, 0]

    for x, y in positions:

        if x == middle_x or y == middle_y:
            continue

        if x < middle_x and y < middle_y:
            quadrants[0] += 1

        elif x > middle_x and y < middle_y:
            quadrants[1] += 1

        elif x < middle_x and y > middle_y:
            quadrants[2] += 1

        else:
            quadrants[3] += 1

    return quadrants, prod(quadrants)


def solve_part1(robots):
    positions = calculate_positions(robots, SECONDS)

    quadrants, safety_factor = calculate_safety_factor(positions)

    print("\nPART 1")
    print("-" * 50)

    print(f"Robots after {SECONDS} seconds:")
    print(f"Top-left:     {quadrants[0]}")
    print(f"Top-right:    {quadrants[1]}")
    print(f"Bottom-left:  {quadrants[2]}")
    print(f"Bottom-right: {quadrants[3]}")

    print(f"\nSafety factor: {safety_factor}")

    return safety_factor


# --------------------------------------------------
# PART 2
# --------------------------------------------------

def circular_span(values, size):
    """
    Calculate the smallest continuous interval on a
    wrapping axis containing all supplied coordinates.
    """

    values = sorted(set(values))

    if len(values) <= 1:
        return len(values)

    gaps = []

    for i in range(len(values)):
        current = values[i]
        following = values[(i + 1) % len(values)]

        gap = (following - current) % size
        gaps.append(gap)

    return size - max(gaps) + 1


def count_adjacent(positions):
    """
    Count neighboring occupied tiles.
    Checks horizontal, vertical and diagonal neighbors.
    """

    occupied = set(positions)

    directions = [
        (1, 0),
        (0, 1),
        (1, 1),
        (-1, 1)
    ]

    adjacent = 0

    for x, y in occupied:
        for dx, dy in directions:
            nx = (x + dx) % WIDTH
            ny = (y + dy) % HEIGHT

            if (nx, ny) in occupied:
                adjacent += 1

    return adjacent


def longest_horizontal_run(positions):
    """
    Find the longest continuous horizontal sequence
    of occupied tiles, including across the wrapping edge.
    """

    occupied = set(positions)
    longest = 0

    for y in range(HEIGHT):
        row = {x for x, py in occupied if py == y}

        if not row:
            continue

        # Check the row twice to handle wrapping.
        current = 0

        for x in range(WIDTH * 2):
            if (x % WIDTH) in row:
                current += 1
                longest = max(longest, min(current, WIDTH))
            else:
                current = 0

    return longest


def analyze_configuration(positions):
    """
    Calculate measurements used to identify
    compact configurations that may contain the tree.
    """

    xs = [x for x, y in positions]
    ys = [y for x, y in positions]

    width = circular_span(xs, WIDTH)
    height = circular_span(ys, HEIGHT)

    area = width * height

    adjacent = count_adjacent(positions)
    horizontal_run = longest_horizontal_run(positions)

    return {
        "area": area,
        "width": width,
        "height": height,
        "adjacent": adjacent,
        "horizontal_run": horizontal_run
    }


def search_christmas_tree(robots):
    """
    Search the complete repeating robot cycle.

    Configurations are ranked by:
    1. Number of neighboring occupied tiles (higher is better).
    2. Bounding area (smaller is better).
    3. Longest horizontal run (higher is better).

    These are search heuristics, not a guaranteed
    mathematical definition of a Christmas tree.
    """

    cycle = lcm(WIDTH, HEIGHT)

    candidates = []

    print("\nPART 2")
    print("-" * 65)
    print(f"Searching {cycle} seconds...")
    
    for seconds in range(cycle):
        positions = calculate_positions(robots, seconds)

        metrics = analyze_configuration(positions)

        candidates.append({
            "seconds": seconds,
            "positions": positions,
            **metrics
        })

    # Rank the most promising configurations.
    candidates.sort(
        key=lambda item: (
            -item["adjacent"],
            item["area"],
            -item["horizontal_run"]
        )
    )

    print("\nMost promising configurations:")
    print("-" * 75)

    print(
        f"{'Seconds':>8} "
        f"{'Area':>8} "
        f"{'Adjacent':>10} "
        f"{'Run':>8} "
        f"{'Width':>8} "
        f"{'Height':>8}"
    )

    for candidate in candidates[:10]:
        print(
            f"{candidate['seconds']:8} "
            f"{candidate['area']:8} "
            f"{candidate['adjacent']:10} "
            f"{candidate['horizontal_run']:8} "
            f"{candidate['width']:8} "
            f"{candidate['height']:8}"
        )

    return candidates


# --------------------------------------------------
# DISPLAY ROBOT MAP
# --------------------------------------------------

def print_map(positions):
    grid = Counter(positions)

    print("\nRobot configuration:\n")

    for y in range(HEIGHT):
        row = ""

        for x in range(WIDTH):
            count = grid[(x, y)]

            if count == 0:
                row += "."
            elif count < 10:
                row += str(count)
            else:
                row += "*"

        print(row)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    robots = read_robots(INPUT_FILE)

    print(f"Robots found: {len(robots)}")

    # Part 1
    part1 = solve_part1(robots)

    # Part 2
    candidates = search_christmas_tree(robots)

    best = candidates[0]

    print("\n" + "=" * 65)
    print("PART 2 - BEST CANDIDATE")
    print("=" * 65)

    print(f"Seconds elapsed: {best['seconds']}")
    print(f"Bounding area:   {best['area']}")
    print(f"Adjacent tiles:  {best['adjacent']}")

    print_map(best["positions"])

    print("\n" + "=" * 65)
    print("FINAL RESULTS")
    print("=" * 65)

    print(f"Part 1: {part1}")
    print(f"Part 2 candidate: {best['seconds']} seconds")


if __name__ == "__main__":
    main()
