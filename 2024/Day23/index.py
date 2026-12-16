
INPUT_FILE = "2024/Day23/input.txt"


def read_network():
    connections = {}

    with open(INPUT_FILE, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            a, b = line.split("-")

            connections.setdefault(a, set()).add(b)
            connections.setdefault(b, set()).add(a)

    return connections


def find_triangles(network):
    triangles = set()

    for a in network:
        for b in network[a]:
            if b <= a:
                continue

            common = network[a] & network[b]

            for c in common:
                if c > b:
                    triangles.add((a, b, c))

    return triangles


def solve_part1(network):
    triangles = find_triangles(network)

    matching_triangles = [
        triangle
        for triangle in triangles
        if any(computer.startswith("t") for computer in triangle)
    ]

    print(f"Total triangles: {len(triangles)}")
    print(
        "Triangles containing a computer starting with 't': "
        f"{len(matching_triangles)}"
    )

    print("\nMatching triangles:")

    for triangle in sorted(matching_triangles):
        print(",".join(triangle))

    return len(matching_triangles)


def bron_kerbosch(network):
    """
    Find the largest clique using the Bron-Kerbosch algorithm.
    """

    largest_clique = set()

    def search(current, candidates, excluded):
        nonlocal largest_clique

        # No larger clique can be found from this branch
        if len(current) + len(candidates) <= len(largest_clique):
            return

        if not candidates and not excluded:
            if len(current) > len(largest_clique):
                largest_clique = current.copy()
            return

        # Pivot selection reduces the search space
        union = candidates | excluded

        if union:
            pivot = max(
                union,
                key=lambda node: len(candidates & network[node])
            )
            nodes_to_check = candidates - network[pivot]
        else:
            nodes_to_check = candidates.copy()

        for node in list(nodes_to_check):
            search(
                current | {node},
                candidates & network[node],
                excluded & network[node]
            )

            candidates.remove(node)
            excluded.add(node)

            # Prune if this branch cannot beat the current best
            if len(current) + len(candidates) <= len(largest_clique):
                break

    search(set(), set(network), set())

    return largest_clique


def solve_part2(network):
    largest_clique = bron_kerbosch(network)

    password = ",".join(sorted(largest_clique))

    print(f"Largest clique size: {len(largest_clique)}")
    print(f"LAN party password: {password}")

    return password


def main():
    network = read_network()

    print("=" * 50)
    print("PART 1")
    print("=" * 50)

    part1 = solve_part1(network)

    print("\n" + "=" * 50)
    print("PART 2")
    print("=" * 50)

    part2 = solve_part2(network)

    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
