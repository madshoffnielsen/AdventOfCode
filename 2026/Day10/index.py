
from collections import deque
from pathlib import Path
from functools import lru_cache
import heapq
import itertools
import re
import math


INPUT_FILE = Path("2026/Day10/input.txt")

WALL = "#"
ROBOT = "@"
SHELTER = "S"

INF = 10**12

DIRECTIONS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}


# ---------------------------------------------------------
# INPUT
# ---------------------------------------------------------

def read_regions(filename):
    text = filename.read_text(encoding="utf-8").strip()

    blocks = re.split(r"\r?\n\s*\r?\n", text)

    return [
        [line.strip() for line in block.splitlines() if line.strip()]
        for block in blocks
        if block.strip()
    ]


def find_positions(grid):
    robots = []
    shelters = []

    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile == ROBOT:
                robots.append((r, c))
            elif tile == SHELTER:
                shelters.append((r, c))

    return robots, shelters


# ---------------------------------------------------------
# SHARED BFS
# ---------------------------------------------------------

def bfs_distances(grid, start):
    rows = len(grid)
    cols = len(grid[0])

    distances = [[-1] * cols for _ in range(rows)]

    queue = deque([start])
    distances[start[0]][start[1]] = 0

    while queue:
        r, c = queue.popleft()

        for dr, dc in DIRECTIONS.values():
            nr = r + dr
            nc = c + dc

            if not (0 <= nr < rows and 0 <= nc < cols):
                continue

            if grid[nr][nc] == WALL:
                continue

            if distances[nr][nc] != -1:
                continue

            distances[nr][nc] = distances[r][c] + 1
            queue.append((nr, nc))

    return distances


# ---------------------------------------------------------
# HUNGARIAN ALGORITHM
# ---------------------------------------------------------

def hungarian(cost):
    """Return the minimum assignment cost for a square matrix."""
    n = len(cost)

    if n == 0:
        return 0

    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0

        minv = [INF] * (n + 1)
        used = [False] * (n + 1)

        while True:
            used[j0] = True
            i0 = p[j0]

            delta = INF
            j1 = 0

            for j in range(1, n + 1):
                if not used[j]:
                    current = (
                        cost[i0 - 1][j - 1]
                        - u[i0]
                        - v[j]
                    )

                    if current < minv[j]:
                        minv[j] = current
                        way[j] = j0

                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j

            if delta >= INF:
                return INF

            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta

            j0 = j1

            if p[j0] == 0:
                break

        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1

            if j0 == 0:
                break

    assignment = [0] * n

    for j in range(1, n + 1):
        assignment[p[j] - 1] = j - 1

    total = sum(
        cost[i][assignment[i]]
        for i in range(n)
    )

    return total


# ---------------------------------------------------------
# PART 1
# ---------------------------------------------------------

def solve_part1(grid):
    robots, shelters = find_positions(grid)

    if len(robots) != len(shelters):
        raise ValueError("Robot and shelter counts do not match.")

    if not robots:
        return 0

    cost = []

    for robot in robots:
        distances = bfs_distances(grid, robot)

        row = []

        for shelter in shelters:
            distance = distances[shelter[0]][shelter[1]]

            row.append(INF if distance == -1 else distance)

        cost.append(row)

    result = hungarian(cost)

    if result >= INF:
        raise ValueError("No valid assignment exists.")

    return result


# ---------------------------------------------------------
# PART 2 - BROADCAST MODE
# ---------------------------------------------------------

def build_broadcast_map(grid):
    rows = len(grid)
    cols = len(grid[0])

    positions = []
    position_to_id = {}

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != WALL:
                position_to_id[(r, c)] = len(positions)
                positions.append((r, c))

    neighbors = []

    for r, c in positions:
        adjacent = {}

        for direction, (dr, dc) in DIRECTIONS.items():
            nr = r + dr
            nc = c + dc

            adjacent[direction] = position_to_id.get((nr, nc))

        neighbors.append(adjacent)

    robot_positions, shelter_positions = find_positions(grid)

    robots = tuple(sorted(
        position_to_id[pos]
        for pos in robot_positions
    ))

    shelters = [
        position_to_id[pos]
        for pos in shelter_positions
    ]

    return positions, neighbors, robots, shelters


def broadcast_move(state, direction, positions, neighbors):
    """
    Move all robots in one broadcast instruction.

    Robots are processed from front to back so a robot can
    enter a position vacated by another robot moving in the
    same direction.
    """
    if direction == "U":
        order = sorted(
            state,
            key=lambda i: positions[i][0]
        )

    elif direction == "D":
        order = sorted(
            state,
            key=lambda i: positions[i][0],
            reverse=True
        )

    elif direction == "L":
        order = sorted(
            state,
            key=lambda i: positions[i][1]
        )

    else:
        order = sorted(
            state,
            key=lambda i: positions[i][1],
            reverse=True
        )

    occupied = set(state)

    for robot in order:
        occupied.remove(robot)

        destination = neighbors[robot][direction]

        if destination is not None and destination not in occupied:
            occupied.add(destination)
        else:
            occupied.add(robot)

    return tuple(sorted(occupied))


def solve_part2(grid, region_number=None):
    """
    Find the minimum number of broadcast instructions using A*.

    The heuristic combines:
      1. The maximum nearest-shelter distance.
      2. The minimum robot-to-shelter assignment cost divided
         by the number of robots.

    Both are lower bounds, preserving optimality.
    """
    positions, neighbors, initial, shelters = build_broadcast_map(grid)

    robot_count = len(initial)

    if robot_count != len(shelters):
        raise ValueError("Robot and shelter counts do not match.")

    if robot_count == 0:
        return 0

    shelter_set = set(shelters)

    # Calculate distances from every shelter to every
    # reachable walkable position.
    shelter_distances = []

    for shelter in shelters:
        shelter_pos = positions[shelter]

        grid_distances = bfs_distances(grid, shelter_pos)

        distance_map = []

        for r, c in positions:
            distance_map.append(grid_distances[r][c])

        shelter_distances.append(distance_map)

    # Transpose into position -> shelter distances.
    position_distances = []

    for position_id in range(len(positions)):
        position_distances.append([
            shelter_distances[s][position_id]
            for s in range(robot_count)
        ])

    # Cache the heuristic for configurations.
    @lru_cache(maxsize=None)
    def heuristic(state):
        if all(position in shelter_set for position in state):
            return 0

        cost = []

        for robot in state:
            distances = position_distances[robot]

            row = [
                INF if distance < 0 else distance
                for distance in distances
            ]

            cost.append(row)

        # Minimum total distance when assigning each robot
        # to a different shelter.
        assignment_cost = hungarian(cost)

        if assignment_cost >= INF:
            return INF

        # A robot cannot move more than one tile per instruction.
        nearest_distances = [
            min(row)
            for row in cost
        ]

        if any(distance >= INF for distance in nearest_distances):
            return INF

        max_distance = max(nearest_distances)

        # At most robot_count robots can move one tile each
        # during one broadcast instruction.
        average_distance = math.ceil(
            assignment_cost / robot_count
        )

        return max(max_distance, average_distance)

    def is_goal(state):
        return all(position in shelter_set for position in state)

    if is_goal(initial):
        return 0

    initial_h = heuristic(initial)

    if initial_h >= INF:
        raise ValueError("No valid solution exists.")

    # Heap entries:
    # (estimated total cost, instructions used, unique ID, state)
    counter = itertools.count()

    heap = [
        (initial_h, 0, next(counter), initial)
    ]

    best_distance = {initial: 0}

    expanded = 0

    while heap:
        estimated_total, distance, _, state = heapq.heappop(heap)

        if distance != best_distance.get(state):
            continue

        if is_goal(state):
            return distance

        expanded += 1

        if expanded % 100000 == 0:
            prefix = (
                f"Region {region_number}: "
                if region_number is not None
                else ""
            )

            print(
                f"{prefix}expanded {expanded:,} configurations, "
                f"queue size {len(heap):,}"
            )

        for direction in DIRECTIONS:
            next_state = broadcast_move(
                state,
                direction,
                positions,
                neighbors
            )

            if next_state == state:
                continue

            next_distance = distance + 1

            if next_distance >= best_distance.get(next_state, INF):
                continue

            h = heuristic(next_state)

            if h >= INF:
                continue

            best_distance[next_state] = next_distance

            heapq.heappush(
                heap,
                (
                    next_distance + h,
                    next_distance,
                    next(counter),
                    next_state
                )
            )

    raise ValueError("No solution exists for this region.")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    regions = read_regions(INPUT_FILE)

    part1_results = []
    part2_results = []

    print("=" * 50)
    print("PART 1 - INDIVIDUAL INSTRUCTIONS")
    print("=" * 50)

    for i, grid in enumerate(regions, start=1):
        result = solve_part1(grid)
        part1_results.append(result)

        print(f"Region {i}: {result}")

    product_part1 = math.prod(part1_results)

    print()
    print(f"Part 1 product: {product_part1}")

    print()
    print("=" * 50)
    print("PART 2 - BROADCAST MODE")
    print("=" * 50)

    for i, grid in enumerate(regions, start=1):
        print(f"\nSolving region {i}...")

        result = solve_part2(grid, i)
        part2_results.append(result)

        print(f"Region {i}: {result}")

    product_part2 = math.prod(part2_results)

    print()
    print("=" * 50)
    print(f"Part 2 product: {product_part2}")
    print("=" * 50)


if __name__ == "__main__":
    main()
