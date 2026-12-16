
from collections import deque


INPUT_FILE = "2024/Day12/input.txt"


def read_map(filename):
    with open(filename, "r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def find_regions(grid):
    rows = len(grid)
    cols = len(grid[0])

    visited = set()
    regions = []

    directions = [
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1)    # Right
    ]

    for r in range(rows):
        for c in range(cols):

            if (r, c) in visited:
                continue

            plant = grid[r][c]
            region = set()
            queue = deque([(r, c)])

            visited.add((r, c))

            # Flood fill: find all connected plots
            while queue:
                cr, cc = queue.popleft()
                region.add((cr, cc))

                for dr, dc in directions:
                    nr = cr + dr
                    nc = cc + dc

                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and (nr, nc) not in visited
                        and grid[nr][nc] == plant
                    ):
                        visited.add((nr, nc))
                        queue.append((nr, nc))

            regions.append((plant, region))

    return regions


def calculate_perimeter(region):
    perimeter = 0

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    for r, c in region:
        for dr, dc in directions:
            if (r + dr, c + dc) not in region:
                perimeter += 1

    return perimeter


def calculate_sides(region):
    sides = 0

    # Each boundary edge is identified by its orientation,
    # grid line and position along that line.
    edges = {
        "horizontal": {},
        "vertical": {}
    }

    for r, c in region:

        # Top edge
        if (r - 1, c) not in region:
            edges["horizontal"].setdefault(("top", r), set()).add(c)

        # Bottom edge
        if (r + 1, c) not in region:
            edges["horizontal"].setdefault(("bottom", r + 1), set()).add(c)

        # Left edge
        if (r, c - 1) not in region:
            edges["vertical"].setdefault(("left", c), set()).add(r)

        # Right edge
        if (r, c + 1) not in region:
            edges["vertical"].setdefault(("right", c + 1), set()).add(r)

    # Count continuous sections of boundary edges.
    for orientation in edges.values():
        for positions in orientation.values():

            previous = None

            for position in sorted(positions):
                if previous is None or position != previous + 1:
                    sides += 1

                previous = position

    return sides


def solve():
    grid = read_map(INPUT_FILE)
    regions = find_regions(grid)

    part1 = 0
    part2 = 0

    print("Garden regions:")
    print("-" * 55)

    for plant, region in regions:
        area = len(region)
        perimeter = calculate_perimeter(region)
        sides = calculate_sides(region)

        price1 = area * perimeter
        price2 = area * sides

        part1 += price1
        part2 += price2

        print(
            f"Plant: {plant} | "
            f"Area: {area:4} | "
            f"Perimeter: {perimeter:4} | "
            f"Sides: {sides:4} | "
            f"Part 1: {price1:6} | "
            f"Part 2: {price2:6}"
        )

    print("-" * 55)
    print(f"Part 1 total price: {part1}")
    print(f"Part 2 total price: {part2}")


if __name__ == "__main__":
    solve()
