
import re
import heapq
from collections import deque

# ============================================================
# Configuration
# ============================================================

INPUT_FILE = "2026/Day12/input.txt"

SIZE = 19
EXPANSIONS = 9

# Directions: North, East, South, West
N, E, S, W = range(4)

DIRECTIONS = [
    (-1, 0),
    (0, 1),
    (1, 0),
    (0, -1)
]

# Doorway positions in each room
PORTALS = [
    (0, SIZE // 2),
    (SIZE // 2, SIZE - 1),
    (SIZE - 1, SIZE // 2),
    (SIZE // 2, 0)
]

INF = float("inf")


# ============================================================
# Parse puzzle input
# ============================================================

def parse_input(filename):

    with open(filename, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    rooms = {}
    i = 0

    def get_rows(count, room_name, map_name):
        nonlocal i

        rows = []

        while len(rows) < count:

            if i >= len(lines):
                raise ValueError(
                    f"Unexpected end of input in {room_name} {map_name}"
                )

            line = lines[i].strip()
            i += 1

            if line:
                rows.append(line)

        for row in rows:
            if len(row) != SIZE:
                raise ValueError(
                    f"Invalid row width in {room_name} {map_name}: "
                    f"{len(row)} instead of {SIZE}"
                )

        return rows

    while i < len(lines):

        if not lines[i].strip():
            i += 1
            continue

        match = re.fullmatch(r'Room "(.+)":', lines[i].strip())

        if not match:
            raise ValueError(
                f"Invalid room header at line {i + 1}: {lines[i]}"
            )

        name = match.group(1)
        i += 1

        if name in rooms:
            raise ValueError(f"Duplicate room definition: {name}")

        recursive = get_rows(SIZE, name, "recursive map")
        mundane = get_rows(SIZE, name, "mundane map")

        rooms[name] = {
            "recursive": recursive,
            "mundane": mundane
        }

    if "T" not in rooms:
        raise ValueError('Starting room "T" not found')

    # Validate recursive room references.
    known_rooms = set(rooms)

    for name, room in rooms.items():

        for r, row in enumerate(room["recursive"]):
            for c, character in enumerate(row):

                if character not in known_rooms:
                    raise ValueError(
                        f"Unknown room type {character!r} "
                        f"in room {name}, row {r}, column {c}"
                    )

    # Validate mundane maps.
    for name, room in rooms.items():

        for row in room["mundane"]:
            for character in row:

                if character not in ".#":
                    raise ValueError(
                        f"Invalid character {character!r} "
                        f"in mundane map of room {name}"
                    )

        # Validate all four doorways.
        for r, c in PORTALS:

            if room["mundane"][r][c] != ".":
                raise ValueError(
                    f"Closed doorway in mundane room {name} "
                    f"at position ({r}, {c})"
                )

    return rooms


# ============================================================
# Step 1: Calculate mundane room distances
# ============================================================

def mundane_distances(grid):
    """
    Calculate shortest distances between all four doorways
    in one fully deployed mundane room using BFS.
    """

    distances = [[INF] * 4 for _ in range(4)]

    for source in range(4):

        sr, sc = PORTALS[source]

        queue = deque([(sr, sc, 0)])
        visited = {(sr, sc)}

        while queue:

            r, c, distance = queue.popleft()

            for target in range(4):

                if (r, c) == PORTALS[target]:
                    distances[source][target] = distance

            if all(d != INF for d in distances[source]):
                break

            for dr, dc in DIRECTIONS:

                nr = r + dr
                nc = c + dc

                if not (0 <= nr < SIZE and 0 <= nc < SIZE):
                    continue

                if grid[nr][nc] != ".":
                    continue

                if (nr, nc) in visited:
                    continue

                visited.add((nr, nc))
                queue.append((nr, nc, distance + 1))

    return distances


# ============================================================
# Step 2: Build recursive room graph
# ============================================================

def node_id(r, c, direction):
    """
    Each child room has four doorway nodes.
    """

    return (r * SIZE + c) * 4 + direction


def build_graph(room_map, previous_distances):
    """
    Build a graph representing one recursively expanded room.

    Each child room is represented by four doorway nodes.

    Internal edges:
        Shortest distances through the child room.

    External edges:
        Connections between adjacent child rooms.
    """

    node_count = SIZE * SIZE * 4

    graph = [[] for _ in range(node_count)]

    # --------------------------------------------------------
    # Internal connections within child rooms
    # --------------------------------------------------------

    for r in range(SIZE):
        for c in range(SIZE):

            room_type = room_map[r][c]

            child_distances = previous_distances[room_type]

            base = (r * SIZE + c) * 4

            for a in range(4):
                for b in range(a + 1, 4):

                    distance = child_distances[a][b]

                    if distance == INF:
                        continue

                    u = base + a
                    v = base + b

                    graph[u].append((v, distance))
                    graph[v].append((u, distance))

    # --------------------------------------------------------
    # Connections between adjacent child rooms
    # --------------------------------------------------------

    for r in range(SIZE):
        for c in range(SIZE):

            # East connection
            if c + 1 < SIZE:

                u = node_id(r, c, E)
                v = node_id(r, c + 1, W)

                graph[u].append((v, 1))
                graph[v].append((u, 1))

            # South connection
            if r + 1 < SIZE:

                u = node_id(r, c, S)
                v = node_id(r + 1, c, N)

                graph[u].append((v, 1))
                graph[v].append((u, 1))

    return graph


# ============================================================
# Step 3: Dijkstra shortest path
# ============================================================

def dijkstra(graph, start):

    distances = [INF] * len(graph)

    distances[start] = 0

    queue = [(0, start)]

    while queue:

        current_distance, u = heapq.heappop(queue)

        if current_distance != distances[u]:
            continue

        for v, weight in graph[u]:

            new_distance = current_distance + weight

            if new_distance < distances[v]:

                distances[v] = new_distance

                heapq.heappush(
                    queue,
                    (new_distance, v)
                )

    return distances


# ============================================================
# Step 4: Calculate recursive room distances
# ============================================================

def recursive_room_distances(room_map, previous_distances):
    """
    Calculate shortest distances between the four outer
    doorways of a recursively expanded room.
    """

    graph = build_graph(room_map, previous_distances)

    # Outer doorways of the expanded room.
    terminals = [
        node_id(0, SIZE // 2, N),
        node_id(SIZE // 2, SIZE - 1, E),
        node_id(SIZE - 1, SIZE // 2, S),
        node_id(SIZE // 2, 0, W)
    ]

    result = [[INF] * 4 for _ in range(4)]

    for source in range(4):

        distances = dijkstra(
            graph,
            terminals[source]
        )

        for target in range(4):

            result[source][target] = distances[
                terminals[target]
            ]

    return result


# ============================================================
# Step 5: Perform recursive expansions
# ============================================================

def solve(rooms):

    print()
    print("DEPLOYING MUNDANE ROOMS")
    print("-" * 50)

    # Level zero:
    # Every room is deployed using its mundane map.

    previous_distances = {}

    for name, room in rooms.items():

        previous_distances[name] = mundane_distances(
            room["mundane"]
        )

    print(f"Processed {len(rooms)} mundane room types.")

    # --------------------------------------------------------
    # Recursive expansions
    # --------------------------------------------------------

    print()
    print("RECURSIVE EXPANSIONS")
    print("-" * 50)

    for level in range(1, EXPANSIONS + 1):

        print(f"Expansion {level}/{EXPANSIONS}...")

        current_distances = {}

        for name, room in rooms.items():

            current_distances[name] = recursive_room_distances(
                room["recursive"],
                previous_distances
            )

        previous_distances = current_distances

        # Total shortest path through the expanded T room.
        current_result = previous_distances["T"][W][E]

        print(f"  Total distance: {current_result}")

    # --------------------------------------------------------
    # Final answer
    # --------------------------------------------------------

    return previous_distances["T"][W][E]


# ============================================================
# Main
# ============================================================

def main():

    print("Loading puzzle input...")

    rooms = parse_input(INPUT_FILE)

    print(f"Loaded {len(rooms)} room types.")

    answer = solve(rooms)

    print()
    print("=" * 50)
    print("FINAL ANSWER")
    print("=" * 50)

    if answer == INF:
        print("No path exists.")
    else:
        print(f"Minimum number of steps: {answer}")

    print("=" * 50)


if __name__ == "__main__":
    main()
