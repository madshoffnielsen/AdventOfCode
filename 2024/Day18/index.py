
from collections import deque
from pathlib import Path


def load_input(filename):
    positions = []

    for line in Path(filename).read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line:
            continue

        x, y = map(int, line.split(","))
        positions.append((x, y))

    return positions


def create_grid(positions, size, byte_count):
    grid = [
        [False for _ in range(size)]
        for _ in range(size)
    ]

    for x, y in positions[:byte_count]:
        if 0 <= x < size and 0 <= y < size:
            grid[y][x] = True

    return grid


def shortest_path(grid):
    size = len(grid)

    start = (0, 0)
    end = (size - 1, size - 1)

    if grid[0][0] or grid[end[1]][end[0]]:
        return -1

    queue = deque([(0, 0, 0)])
    visited = {(0, 0)}

    directions = [
        (0, -1),  # Up
        (0, 1),   # Down
        (-1, 0),  # Left
        (1, 0)    # Right
    ]

    while queue:
        x, y, steps = queue.popleft()

        if (x, y) == end:
            return steps

        for dx, dy in directions:
            nx = x + dx
            ny = y + dy

            if (
                0 <= nx < size
                and 0 <= ny < size
                and not grid[ny][nx]
                and (nx, ny) not in visited
            ):
                visited.add((nx, ny))
                queue.append((nx, ny, steps + 1))

    return -1


def solve_part1(positions, size, byte_count):
    grid = create_grid(positions, size, byte_count)
    return shortest_path(grid)


def solve_part2(positions, size):
    # Binary search for the first byte that blocks the path.
    low = 0
    high = len(positions)

    while low < high:
        mid = (low + high) // 2

        grid = create_grid(positions, size, mid + 1)

        if shortest_path(grid) == -1:
            high = mid
        else:
            low = mid + 1

    if low >= len(positions):
        raise ValueError("No byte blocks the path")

    x, y = positions[low]

    return f"{x},{y}"


def main():
    filename = "2024/Day18/input.txt"

    # Puzzle settings
    GRID_SIZE = 71
    BYTE_COUNT = 1024

    positions = load_input(filename)

    print("Advent of Code 2024 - Day 18")
    print("=" * 40)

    # Part 1
    part1 = solve_part1(
        positions,
        GRID_SIZE,
        BYTE_COUNT
    )

    print("\nPart 1:")
    print(part1)

    # Part 2
    part2 = solve_part2(
        positions,
        GRID_SIZE
    )

    print("\nPart 2:")
    print(part2)


if __name__ == "__main__":
    main()
