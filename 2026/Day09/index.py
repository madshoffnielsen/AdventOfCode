
from collections import deque

import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, vstack


INPUT_FILE = "2026/Day09/input.txt"

DIRECTIONS = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1)
}

OPPOSITE = {
    "U": "D",
    "D": "U",
    "L": "R",
    "R": "L"
}

SHAPES = {
    frozenset(("U", "D")): "|",
    frozenset(("L", "R")): "-",
    frozenset(("D", "R")): "F",
    frozenset(("D", "L")): "7",
    frozenset(("U", "R")): "L",
    frozenset(("U", "L")): "J"
}

SYMBOL_SHAPES = {
    symbol: shape
    for shape, symbol in SHAPES.items()
}

PRINT_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}


# ---------------------------------------------------------
# INPUT
# ---------------------------------------------------------

def read_board(filename):
    with open(filename, "r", encoding="utf-8") as file:
        board = [
            list(line.strip())
            for line in file
            if line.strip()
        ]

    if not board:
        raise ValueError("Input file is empty.")

    width = len(board[0])

    for row_number, row in enumerate(board, start=1):

        if len(row) != width:
            raise ValueError(
                f"Incorrect width on row {row_number}."
            )

        invalid = set(row) - set(".#|-F7LJ")

        if invalid:
            raise ValueError(
                f"Invalid characters on row {row_number}: {invalid}"
            )

    return board


def calculate_print_time(board):
    total = 0
    known = 0
    unknown = 0

    for row in range(len(board)):
        for col in range(len(board[0])):

            tile = board[row][col]

            if tile == "#":
                continue

            if tile == ".":
                unknown += 1
                continue

            position_factor = 1 + row + 1000 * col

            total += PRINT_TIMES[tile] * position_factor
            known += 1

    return total, known, unknown


def print_board(board):
    for row in board:
        print("".join(row))


# ---------------------------------------------------------
# PART 1
# ---------------------------------------------------------

def solve_part1(board):
    """Deduce all locally forced trace shapes."""

    cells = [
        (r, c)
        for r in range(len(board))
        for c in range(len(board[0]))
        if board[r][c] != "#"
    ]

    index = {
        cell: i
        for i, cell in enumerate(cells)
    }

    domains = []

    for r, c in cells:

        tile = board[r][c]

        if tile == ".":
            domains.append(set(SHAPES.keys()))
        else:
            domains.append({SYMBOL_SHAPES[tile]})

    neighbors = []

    for r, c in cells:

        current = {}

        for direction, (dr, dc) in DIRECTIONS.items():

            position = (r + dr, c + dc)

            if position in index:
                current[direction] = index[position]

        neighbors.append(current)

    queue = deque(
        (i, direction)
        for i in range(len(cells))
        for direction in DIRECTIONS
    )

    while queue:

        i, direction = queue.popleft()

        neighbor = neighbors[i].get(direction)

        old_domain = domains[i]

        if neighbor is None:

            new_domain = {
                shape
                for shape in old_domain
                if direction not in shape
            }

        else:

            opposite = OPPOSITE[direction]

            new_domain = {
                shape
                for shape in old_domain
                if any(
                    (direction in shape)
                    == (opposite in other_shape)
                    for other_shape in domains[neighbor]
                )
            }

        if new_domain == old_domain:
            continue

        if not new_domain:
            raise ValueError(
                f"Contradictory constraints at {cells[i]}"
            )

        domains[i] = new_domain

        for other_direction in DIRECTIONS:

            other = neighbors[i].get(other_direction)

            if other is not None:
                queue.append((
                    other,
                    OPPOSITE[other_direction]
                ))

    repaired = [row.copy() for row in board]

    for i, (r, c) in enumerate(cells):

        if len(domains[i]) == 1:
            shape = next(iter(domains[i]))
            repaired[r][c] = SHAPES[shape]

    return repaired


# ---------------------------------------------------------
# PART 2: GRAPH CONSTRUCTION
# ---------------------------------------------------------

def build_graph(board):
    """
    Each non-obstruction tile becomes a graph vertex.

    Each possible connection between adjacent tiles
    becomes an edge.

    Edge state:
        -1 = undecided
         0 = disconnected
         1 = connected
    """

    height = len(board)
    width = len(board[0])

    cells = [
        (r, c)
        for r in range(height)
        for c in range(width)
        if board[r][c] != "#"
    ]

    cell_index = {
        cell: i
        for i, cell in enumerate(cells)
    }

    edges = []
    adjacency = [[] for _ in cells]
    edge_direction = {}

    # Create each undirected edge once.
    for i, (r, c) in enumerate(cells):

        for direction in ("D", "R"):

            dr, dc = DIRECTIONS[direction]
            neighbor = (r + dr, c + dc)

            j = cell_index.get(neighbor)

            if j is None:
                continue

            edge_id = len(edges)

            edges.append((i, j))

            adjacency[i].append(edge_id)
            adjacency[j].append(edge_id)

            edge_direction[(i, direction)] = edge_id
            edge_direction[(j, OPPOSITE[direction])] = edge_id

    states = [-1] * len(edges)

    # Existing traces determine their own connections.
    for i, (r, c) in enumerate(cells):

        tile = board[r][c]

        if tile == ".":
            continue

        required = SYMBOL_SHAPES[tile]

        for direction in DIRECTIONS:

            edge_id = edge_direction.get((i, direction))

            if edge_id is None:

                if direction in required:
                    raise ValueError(
                        f"Invalid existing connection at {(r, c)}"
                    )

                continue

            value = 1 if direction in required else 0

            if states[edge_id] not in (-1, value):
                raise ValueError(
                    "Conflicting existing connections."
                )

            states[edge_id] = value

    return cells, edges, adjacency, states


# ---------------------------------------------------------
# PART 2: LOCAL PROPAGATION
# ---------------------------------------------------------

def propagate(states, edges, adjacency):
    """Apply forced degree-two constraints."""

    queue = deque(range(len(adjacency)))
    queued = set(range(len(adjacency)))

    while queue:

        cell = queue.popleft()
        queued.discard(cell)

        incident = adjacency[cell]

        connected = sum(
            states[e] == 1
            for e in incident
        )

        undecided = [
            e for e in incident
            if states[e] == -1
        ]

        if connected > 2:
            raise ValueError("More than two connections at a tile.")

        if connected + len(undecided) < 2:
            raise ValueError("A tile cannot reach two connections.")

        forced_value = None

        if connected == 2:
            forced_value = 0

        elif connected + len(undecided) == 2:
            forced_value = 1

        if forced_value is None:
            continue

        for edge in undecided:

            states[edge] = forced_value

            u, v = edges[edge]

            for neighbor in (u, v):

                if neighbor not in queued:
                    queue.append(neighbor)
                    queued.add(neighbor)


# ---------------------------------------------------------
# PART 2: FIND CONNECTED COMPONENTS
# ---------------------------------------------------------

def get_components(states, edges, adjacency):
    """Find all connected components using selected edges."""

    visited = set()
    components = []

    for start in range(len(adjacency)):

        if start in visited:
            continue

        stack = [start]
        component = []
        component_edges = set()

        while stack:

            cell = stack.pop()

            if cell in visited:
                continue

            visited.add(cell)
            component.append(cell)

            for edge in adjacency[cell]:

                if states[edge] != 1:
                    continue

                component_edges.add(edge)

                u, v = edges[edge]
                neighbor = v if u == cell else u

                if neighbor not in visited:
                    stack.append(neighbor)

        components.append((component, component_edges))

    return components


# ---------------------------------------------------------
# PART 2: INTEGER PROGRAMMING
# ---------------------------------------------------------

def solve_part2(board):
    """
    Find one Hamiltonian circuit containing every
    non-obstruction tile.

    Uses integer programming and subtour elimination.
    """

    print("Building graph...")

    cells, edges, adjacency, states = build_graph(board)

    total_cells = len(cells)

    print("Trace tiles:", total_cells)
    print("Possible connections:", len(edges))

    print("Applying forced connections...")

    propagate(states, edges, adjacency)

    unknown_edges = [
        e
        for e, state in enumerate(states)
        if state == -1
    ]

    unknown_index = {
        edge: i
        for i, edge in enumerate(unknown_edges)
    }

    fixed_degree = [
        sum(states[e] == 1 for e in adjacency[i])
        for i in range(total_cells)
    ]

    active_cells = [
        i
        for i in range(total_cells)
        if fixed_degree[i] < 2
    ]

    active_index = {
        cell: i
        for i, cell in enumerate(active_cells)
    }

    variable_count = len(unknown_edges)

    print("Remaining decisions:", variable_count)

    # Build degree constraints:
    # Every tile must have exactly two connections.
    matrix = lil_matrix(
        (len(active_cells), variable_count),
        dtype=float
    )

    for j, edge in enumerate(unknown_edges):

        u, v = edges[edge]

        if u in active_index:
            matrix[active_index[u], j] = 1

        if v in active_index:
            matrix[active_index[v], j] = 1

    matrix = matrix.tocsr()

    required = np.array([
        2 - fixed_degree[cell]
        for cell in active_cells
    ], dtype=float)

    cuts = []
    cut_keys = set()

    iteration = 0

    # Repeat until all selected traces form one circuit.
    while True:

        iteration += 1

        if variable_count == 0:
            solution = np.array([])
        else:

            if cuts:

                cut_matrix = lil_matrix(
                    (len(cuts), variable_count),
                    dtype=float
                )

                cut_rhs = []

                for i, (columns, rhs) in enumerate(cuts):
                    cut_matrix[i, columns] = 1
                    cut_rhs.append(rhs)

                full_matrix = vstack(
                    [matrix, cut_matrix.tocsr()],
                    format="csr"
                )

                lower = np.concatenate([
                    required,
                    np.full(len(cuts), -np.inf)
                ])

                upper = np.concatenate([
                    required,
                    np.array(cut_rhs, dtype=float)
                ])

            else:

                full_matrix = matrix
                lower = required
                upper = required

            constraints = LinearConstraint(
                full_matrix,
                lower,
                upper
            )

            result = milp(
                c=np.zeros(variable_count),
                integrality=np.ones(variable_count),
                bounds=Bounds(0, 1),
                constraints=constraints,
                options={
                    "time_limit": 300
                }
            )

            if result.x is None:
                raise RuntimeError(
                    "No feasible circuit found. "
                    + result.message
                )

            solution = result.x

        # Combine fixed and selected unknown edges.
        selected_states = states.copy()

        for j, edge in enumerate(unknown_edges):
            selected_states[edge] = (
                1 if solution[j] > 0.5 else 0
            )

        components = get_components(
            selected_states,
            edges,
            adjacency
        )

        print(
            f"Optimization round {iteration}: "
            f"{len(components)} circuit(s)"
        )

        # A single connected component means the solution
        # is one complete closed circuit.
        if len(components) == 1:
            states = selected_states
            break

        # Add subtour elimination constraints.
        new_cuts = 0

        for component, component_edges in components:

            if len(component) == total_cells:
                continue

            component_set = set(component)

            columns = []
            for j, edge in enumerate(unknown_edges):

                u, v = edges[edge]

                if u in component_set and v in component_set:
                    columns.append(j)

            fixed_internal = sum(
                states[e] == 1
                for e in component_edges
            )

            # A proper subset cannot form its own closed loop.
            rhs = len(component) - 1 - fixed_internal

            key = tuple(columns)

            if key in cut_keys:
                continue

            if rhs < 0:
                raise ValueError(
                    "A fixed closed loop prevents a valid solution."
                )

            cut_keys.add(key)
            cuts.append((columns, rhs))
            new_cuts += 1

        if new_cuts == 0:
            raise RuntimeError(
                "No new subtour constraints could be added."
            )

        print("Added subtour constraints:", new_cuts)

    # -----------------------------------------------------
    # RECONSTRUCT THE COMPLETE BOARD
    # -----------------------------------------------------

    repaired = [row.copy() for row in board]

    for i, (r, c) in enumerate(cells):

        connected_directions = set()

        for direction, edge_id in (
            (d, next(
                (
                    e for e in adjacency[i]
                    if (
                        edges[e][0] == cell_index
                        or edges[e][1] == cell_index
                    )
                ),
                None
            ))
            for d in ()
        ):
            pass

        # Determine the four possible connections.
        for direction, (dr, dc) in DIRECTIONS.items():

            neighbor = (r + dr, c + dc)

            # The edge may not exist.
            found = False

            for edge in adjacency[i]:

                u, v = edges[edge]
                other = v if u == i else u

                if cells[other] == neighbor:

                    found = True

                    if states[edge] == 1:
                        connected_directions.add(direction)

                    break

        if not found and len(connected_directions) > 2:
            raise ValueError("Invalid reconstructed tile.")

        shape = frozenset(connected_directions)

        if shape not in SHAPES:
            raise ValueError(
                f"Invalid tile at {(r, c)}: {shape}"
            )

        repaired[r][c] = SHAPES[shape]

    return repaired


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    board = read_board(INPUT_FILE)

    height = len(board)
    width = len(board[0])

    print("Board dimensions:", width, "x", height)

    # PART 1
    print()
    print("=" * 50)
    print("PART 1")
    print("=" * 50)

    part1 = solve_part1(board)

    part1_total, part1_known, part1_unknown = (
        calculate_print_time(part1)
    )

    print("Known traces:", part1_known)
    print("Unresolved traces:", part1_unknown)
    print("Part 1 print time:", part1_total)

    # PART 2
    print()
    print("=" * 50)
    print("PART 2")
    print("=" * 50)

    part2 = solve_part2(board)

    part2_total, part2_known, part2_unknown = (
        calculate_print_time(part2)
    )

    print()
    print("Fully repaired board:")
    print_board(part2)

    print()
    print("Part 2 known traces:", part2_known)
    print("Part 2 unresolved traces:", part2_unknown)
    print("Part 2 print time:", part2_total, "microseconds")


if __name__ == "__main__":
    main()
