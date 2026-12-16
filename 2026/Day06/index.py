
from collections import defaultdict, deque
from math import isqrt
from fractions import Fraction


INPUT_FILE = "2026/Day06/input.txt"

# Required coordinates for Part 2: (x, y)
ANCHOR_COORDINATES = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35)
}


def read_input(filename):
    graph = defaultdict(set)

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            light, connections = line.split("-", 1)
            light = int(light)

            graph[light]

            if connections:
                for connection in connections.split(","):
                    other = int(connection)
                    graph[light].add(other)
                    graph[other].add(light)

    return dict(graph)


def bfs(graph, start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        current = queue.popleft()

        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)

    return distances


def reconstruct_grid(graph):
    total_lights = len(graph)
    size = isqrt(total_lights)

    if size * size != total_lights:
        raise ValueError("The number of lights is not a perfect square.")

    if size < 2:
        raise ValueError("Grid is too small.")

    # Find the four corners.
    corners = [
        light for light, connections in graph.items()
        if len(connections) == 2
    ]

    if len(corners) != 4:
        raise ValueError(
            f"Expected 4 corners, found {len(corners)}."
        )

    # Select one corner as the starting point.
    corner_a = corners[0]

    distances_a = bfs(graph, corner_a)

    # The opposite corner is the farthest corner.
    opposite = max(
        (corner for corner in corners if corner != corner_a),
        key=lambda corner: distances_a[corner]
    )

    # The remaining two corners are adjacent to corner A.
    adjacent = [
        corner for corner in corners
        if corner != corner_a and corner != opposite
    ]

    corner_b, corner_c = adjacent

    distances_b = bfs(graph, corner_b)
    distances_c = bfs(graph, corner_c)

    # Calculate row and column for every light.
    coordinates = {}

    for light in graph:
        da = distances_a[light]
        db = distances_b[light]
        dc = distances_c[light]

        row = (da - db + size - 1) // 2
        col = (da - dc + size - 1) // 2

        coordinates[light] = (row, col)

    return coordinates, size


def find_middle_light(coordinates, size):
    middle = size // 2
    target = (middle, middle)

    for light, coordinate in coordinates.items():
        if coordinate == target:
            return light

    raise ValueError("Could not identify the middle light.")


def find_light_coordinates(coordinates, light_id):
    if light_id not in coordinates:
        raise ValueError(f"Light {light_id} was not found.")

    return coordinates[light_id]


def calculate_oriented_coordinates(grid_coordinates, light_id):
    # Grid coordinates for the three reference lights.
    r1, c1 = grid_coordinates[1]
    r2, c2 = grid_coordinates[2]
    r3, c3 = grid_coordinates[3]

    # Required real-world coordinates.
    x1, y1 = ANCHOR_COORDINATES[1]
    x2, y2 = ANCHOR_COORDINATES[2]
    x3, y3 = ANCHOR_COORDINATES[3]

    # Grid vectors from light 1 to lights 2 and 3.
    a = r2 - r1
    b = c2 - c1
    c = r3 - r1
    d = c3 - c1

    # Determinant of the grid anchor vectors.
    determinant = a * d - b * c

    if determinant == 0:
        raise ValueError(
            "Reference lights 1, 2 and 3 are collinear."
        )

    # Grid coordinates of the target light.
    target_row, target_col = grid_coordinates[light_id]

    dr = target_row - r1
    dc = target_col - c1

    # Solve the transformation using exact fractions.
    alpha = Fraction(dr * d - dc * c, determinant)
    beta = Fraction(a * dc - b * dr, determinant)

    # Apply the same transformation to the supplied coordinates.
    x = Fraction(x1) + alpha * (x2 - x1) + beta * (x3 - x1)
    y = Fraction(y1) + alpha * (y2 - y1) + beta * (y3 - y1)

    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(
            f"Calculated non-integer coordinates: ({x}, {y})"
        )

    return int(x), int(y)


def main():
    try:
        graph = read_input(INPUT_FILE)

        print("============================")
        print("AIRFIELD LIGHTING RESULTS")
        print("============================")

        # Reconstruct the grid.
        grid_coordinates, size = reconstruct_grid(graph)

        print(f"Total lights: {len(graph)}")
        print(f"Grid size: {size} x {size}")

        # Part 1
        middle_light = find_middle_light(
            grid_coordinates, size
        )

        print("\nPART 1")
        print("----------------------------")
        print(f"Middle light ID: {middle_light}")

        # Part 2
        print("\nPART 2")
        print("----------------------------")

        for anchor in (1, 2, 3):
            if anchor not in grid_coordinates:
                raise ValueError(
                    f"Reference light {anchor} is missing."
                )

        target_light = 2026

        target_grid_position = find_light_coordinates(
            grid_coordinates, target_light
        )

        target_coordinates = calculate_oriented_coordinates(
            grid_coordinates, target_light
        )

        print(f"Target light ID: {target_light}")
        print(
            f"Grid position (row, column): "
            f"{target_grid_position}"
        )
        print(
            f"Final coordinates (x, y): "
            f"{target_coordinates}"
        )

        print("\n============================")

    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} was not found.")


if __name__ == "__main__":
    main()
