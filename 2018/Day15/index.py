
from collections import deque
from pathlib import Path


INPUT_FILE = Path("2018/Day15/input.txt")

DIRECTIONS = [
    (-1, 0),  # Up
    (0, -1),  # Left
    (0, 1),   # Right
    (1, 0),   # Down
]


def reading_order(pos):
    x, y = pos
    return y, x


def parse_input():
    grid = []
    units = []

    with INPUT_FILE.open("r") as f:
        for y, line in enumerate(f):
            row = list(line.rstrip("\n"))

            for x, cell in enumerate(row):
                if cell in ("E", "G"):
                    units.append({
                        "type": cell,
                        "pos": (x, y),
                        "hp": 200,
                        "attack": 3,
                        "alive": True,
                    })
                    row[x] = "."

            grid.append(row)

    return grid, units


def adjacent(pos):
    x, y = pos

    for dx, dy in DIRECTIONS:
        yield (x + dx, y + dy)


def bfs(start, grid, occupied):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        pos = queue.popleft()

        for nxt in adjacent(pos):
            x, y = nxt

            if nxt in distances:
                continue

            if not (0 <= y < len(grid) and 0 <= x < len(grid[y])):
                continue

            if grid[y][x] != "." or nxt in occupied:
                continue

            distances[nxt] = distances[pos] + 1
            queue.append(nxt)

    return distances


def simulate(elf_attack=3, abort_on_elf_death=False):
    grid, units = parse_input()

    for unit in units:
        if unit["type"] == "E":
            unit["attack"] = elf_attack

    rounds = 0
    elf_deaths = 0

    while True:
        # Units take turns in reading order.
        turn_order = sorted(
            [u for u in units if u["alive"]],
            key=lambda u: reading_order(u["pos"])
        )

        for unit in turn_order:

            if not unit["alive"]:
                continue

            enemies = [
                u for u in units
                if u["alive"] and u["type"] != unit["type"]
            ]

            # Combat ends when a unit has no remaining enemies.
            if not enemies:
                remaining_hp = sum(
                    u["hp"] for u in units if u["alive"]
                )

                winner = unit["type"]

                return {
                    "rounds": rounds,
                    "hp": remaining_hp,
                    "outcome": rounds * remaining_hp,
                    "winner": winner,
                    "elf_deaths": elf_deaths,
                }

            occupied = {
                u["pos"]
                for u in units
                if u["alive"] and u is not unit
            }

            # --------------------------------------------------
            # MOVEMENT
            # --------------------------------------------------

            adjacent_enemies = [
                enemy for enemy in enemies
                if abs(enemy["pos"][0] - unit["pos"][0])
                + abs(enemy["pos"][1] - unit["pos"][1]) == 1
            ]

            if not adjacent_enemies:

                # Find all open squares adjacent to enemies.
                targets = set()

                for enemy in enemies:
                    for pos in adjacent(enemy["pos"]):
                        x, y = pos

                        if (
                            0 <= y < len(grid)
                            and 0 <= x < len(grid[y])
                            and grid[y][x] == "."
                            and pos not in occupied
                        ):
                            targets.add(pos)

                if targets:
                    # Find reachable positions from current position.
                    distances = bfs(unit["pos"], grid, occupied)

                    reachable = [
                        pos for pos in targets
                        if pos in distances
                    ]

                    if reachable:
                        # Minimum distance, then reading order.
                        destination = min(
                            reachable,
                            key=lambda p: (
                                distances[p],
                                reading_order(p)
                            )
                        )

                        distance = distances[destination]

                        # Find the first step on a shortest path.
                        reverse_distances = bfs(
                            destination, grid, occupied
                        )

                        possible_steps = [
                            pos for pos in adjacent(unit["pos"])
                            if reverse_distances.get(pos) == distance - 1
                        ]

                        if possible_steps:
                            unit["pos"] = min(
                                possible_steps,
                                key=reading_order
                            )

            # --------------------------------------------------
            # ATTACK
            # --------------------------------------------------

            adjacent_enemies = [
                enemy for enemy in enemies
                if abs(enemy["pos"][0] - unit["pos"][0])
                + abs(enemy["pos"][1] - unit["pos"][1]) == 1
            ]

            if adjacent_enemies:

                # Lowest HP, then reading order.
                target = min(
                    adjacent_enemies,
                    key=lambda u: (
                        u["hp"],
                        reading_order(u["pos"])
                    )
                )

                target["hp"] -= unit["attack"]

                # Target dies.
                if target["hp"] <= 0:
                    target["alive"] = False

                    if target["type"] == "E":
                        elf_deaths += 1

                        if abort_on_elf_death:
                            return None

        # A complete round has finished.
        rounds += 1


# ============================================================
# PART 1
# ============================================================

result = simulate()

print("PART 1")
print("------------------------------")
print(f"Winner:       {result['winner']}")
print(f"Full rounds:  {result['rounds']}")
print(f"Remaining HP: {result['hp']}")
print(f"Outcome:      {result['outcome']}")


# ============================================================
# PART 2
# ============================================================

print()
print("PART 2")
print("------------------------------")

elf_attack = 4

while True:
    result = simulate(
        elf_attack=elf_attack,
        abort_on_elf_death=True
    )

    if (
        result is not None
        and result["winner"] == "E"
        and result["elf_deaths"] == 0
    ):
        break

    elf_attack += 1

print(f"Elf attack:   {elf_attack}")
print(f"Winner:       {result['winner']}")
print(f"Full rounds:  {result['rounds']}")
print(f"Remaining HP: {result['hp']}")
print(f"Outcome:      {result['outcome']}")
