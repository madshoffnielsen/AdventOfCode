
import heapq
from pathlib import Path
from collections import defaultdict


INPUT_FILE = Path("2024/Day16/input.txt")

DIRECTIONS = [
    (-1, 0),  # North
    (0, 1),   # East
    (1, 0),   # South
    (0, -1),  # West
]

NORTH = 0
EAST = 1
SOUTH = 2
WEST = 3

START_DIRECTION = EAST


def read_maze():
    return [
        list(line)
        for line in INPUT_FILE.read_text().splitlines()
        if line.strip()
    ]


def find_position(maze, target):
    for r, row in enumerate(maze):
        for c, tile in enumerate(row):
            if tile == target:
                return r, c

    raise ValueError(f"Could not find '{target}' in maze")


# --------------------------------------------------
# DIJKSTRA - PART 1 AND PART 2
# --------------------------------------------------

def dijkstra(maze):
    height = len(maze)
    width = len(maze[0])

    start = find_position(maze, "S")
    end = find_position(maze, "E")

    # State: (row, column, direction)
    start_state = (start[0], start[1], START_DIRECTION)

    distances = {
        start_state: 0
    }

    # Store every predecessor that reaches a state
    # with the same minimum score.
    predecessors = defaultdict(set)

    priority_queue = [
        (0, start_state)
    ]

    while priority_queue:
        score, state = heapq.heappop(priority_queue)

        r, c, direction = state

        # Skip outdated queue entries
        if score > distances[state]:
            continue

        # Possible movements:
        # Clockwise rotation
        # Counterclockwise rotation
        # Forward movement
        moves = []

        moves.append((
            (r, c, (direction + 1) % 4),
            1000
        ))

        moves.append((
            (r, c, (direction - 1) % 4),
            1000
        ))

        dr, dc = DIRECTIONS[direction]

        new_r = r + dr
        new_c = c + dc

        if (
            0 <= new_r < height
            and 0 <= new_c < width
            and maze[new_r][new_c] != "#"
        ):
            moves.append((
                (new_r, new_c, direction),
                1
            ))

        # Process all possible movements
        for new_state, cost in moves:
            new_score = score + cost
            old_score = distances.get(
                new_state,
                float("inf")
            )

            if new_score < old_score:
                distances[new_state] = new_score

                # Replace predecessors with the better route
                predecessors[new_state] = {state}

                heapq.heappush(
                    priority_queue,
                    (new_score, new_state)
                )

            elif new_score == old_score:
                # Keep all equally optimal predecessors
                predecessors[new_state].add(state)

    # Find the best score across all end orientations
    end_states = [
        (end[0], end[1], direction)
        for direction in range(4)
        if (end[0], end[1], direction) in distances
    ]

    if not end_states:
        return None, 0, maze

    best_score = min(
        distances[state]
        for state in end_states
    )

    # Only end states with the optimal score matter
    optimal_end_states = [
        state
        for state in end_states
        if distances[state] == best_score
    ]

    # --------------------------------------------------
    # PART 2: TRACE ALL OPTIMAL PATHS BACKWARDS
    # --------------------------------------------------

    visited_states = set()
    states_to_process = list(optimal_end_states)

    while states_to_process:
        state = states_to_process.pop()

        if state in visited_states:
            continue

        visited_states.add(state)

        # Add all optimal predecessor states
        for previous_state in predecessors[state]:
            if previous_state not in visited_states:
                states_to_process.append(previous_state)

    # Convert orientation states into unique tile positions
    optimal_tiles = {
        (r, c)
        for r, c, direction in visited_states
    }

    # Create a visual representation of all optimal tiles
    result_maze = [row[:] for row in maze]

    for r, c in optimal_tiles:
        if result_maze[r][c] not in ("S", "E"):
            result_maze[r][c] = "O"

    return best_score, len(optimal_tiles), result_maze


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    maze = read_maze()

    part1, part2, result_maze = dijkstra(maze)

    print("Advent of Code 2024 - Day 16")
    print("--------------------------------")
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")

    print("\nAll tiles belonging to optimal paths:")
    print("--------------------------------")

    for row in result_maze:
        print("".join(row))


if __name__ == "__main__":
    main()
