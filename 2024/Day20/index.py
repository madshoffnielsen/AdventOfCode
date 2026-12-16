
from collections import deque
from pathlib import Path


def load_input(filename):
    grid = [
        list(line.strip())
        for line in Path(filename).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    start = None
    end = None

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell == "S":
                start = (x, y)
            elif cell == "E":
                end = (x, y)

    return grid, start, end


def bfs(grid, start):
    height = len(grid)
    width = len(grid[0])

    distances = {start: 0}
    queue = deque([start])

    directions = [
        (0, -1),
        (0, 1),
        (-1, 0),
        (1, 0)
    ]

    while queue:
        x, y = queue.popleft()

        for dx, dy in directions:
            nx = x + dx
            ny = y + dy

            if (
                0 <= nx < width
                and 0 <= ny < height
                and grid[ny][nx] != "#"
                and (nx, ny) not in distances
            ):
                distances[(nx, ny)] = distances[(x, y)] + 1
                queue.append((nx, ny))

    return distances


def find_cheats(grid, start, end, max_cheat_time, minimum_saving):
    from_start = bfs(grid, start)
    from_end = bfs(grid, end)

    normal_time = from_start[end]

    cheats = 0
    savings_count = {}

    # All possible cheat offsets within the allowed duration.
    offsets = []

    for dy in range(-max_cheat_time, max_cheat_time + 1):
        for dx in range(-max_cheat_time, max_cheat_time + 1):
            distance = abs(dx) + abs(dy)

            if 1 <= distance <= max_cheat_time:
                offsets.append((dx, dy, distance))

    # Check every possible starting track position.
    for (x, y), start_distance in from_start.items():

        # Try every possible cheat endpoint.
        for dx, dy, cheat_time in offsets:
            ex = x + dx
            ey = y + dy

            # The cheat must end on normal track.
            if (ex, ey) not in from_end:
                continue

            total_time = (
                start_distance
                + cheat_time
                + from_end[(ex, ey)]
            )

            saving = normal_time - total_time

            if saving > 0:
                savings_count[saving] = (
                    savings_count.get(saving, 0) + 1
                )

                if saving >= minimum_saving:
                    cheats += 1

    return cheats, normal_time, savings_count


def main():
    filename = "2024/Day20/input.txt"

    grid, start, end = load_input(filename)

    print("Advent of Code 2024 - Day 20")
    print("=" * 40)

    # Part 1: Cheats lasting up to 2 picoseconds.
    part1, normal_time, savings1 = find_cheats(
        grid,
        start,
        end,
        max_cheat_time=2,
        minimum_saving=100
    )

    print(f"Normal race time: {normal_time}")

    print("\nPart 1:")
    print(part1)

    # Part 2: Cheats lasting up to 20 picoseconds.
    part2, _, savings2 = find_cheats(
        grid,
        start,
        end,
        max_cheat_time=20,
        minimum_saving=100
    )

    print("\nPart 2:")
    print(part2)


if __name__ == "__main__":
    main()
