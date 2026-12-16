
import re

INPUT_FILE = "2024/Day13/input.txt"

PRIZE_OFFSET = 10_000_000_000_000


def read_machines(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = file.read()

    machines = []

    pattern = (
        r"Button A: X\+(\d+), Y\+(\d+)\s*"
        r"Button B: X\+(\d+), Y\+(\d+)\s*"
        r"Prize: X=(\d+), Y=(\d+)"
    )

    for match in re.finditer(pattern, data):
        ax, ay, bx, by, px, py = map(int, match.groups())

        machines.append({
            "ax": ax,
            "ay": ay,
            "bx": bx,
            "by": by,
            "px": px,
            "py": py
        })

    return machines


def solve_machine(machine, max_presses=None, prize_offset=0):
    ax = machine["ax"]
    ay = machine["ay"]
    bx = machine["bx"]
    by = machine["by"]

    px = machine["px"] + prize_offset
    py = machine["py"] + prize_offset

    # Solve:
    # ax * A + bx * B = px
    # ay * A + by * B = py

    determinant = ax * by - ay * bx

    if determinant == 0:
        return None

    a_num = px * by - py * bx
    b_num = ax * py - ay * px

    # Both solutions must be whole numbers
    if a_num % determinant != 0:
        return None

    if b_num % determinant != 0:
        return None

    a = a_num // determinant
    b = b_num // determinant

    # Button presses cannot be negative
    if a < 0 or b < 0:
        return None

    # Optional maximum number of presses
    if max_presses is not None:
        if a > max_presses or b > max_presses:
            return None

    # Verify the solution
    if ax * a + bx * b != px:
        return None

    if ay * a + by * b != py:
        return None

    return {
        "a": a,
        "b": b,
        "tokens": a * 3 + b
    }


def solve_part(machines, part):
    if part == 1:
        max_presses = 100
        prize_offset = 0
    else:
        max_presses = None
        prize_offset = PRIZE_OFFSET

    total_tokens = 0
    prizes_won = 0

    print(f"\nPART {part}")
    print("-" * 65)

    for index, machine in enumerate(machines, start=1):

        result = solve_machine(
            machine,
            max_presses=max_presses,
            prize_offset=prize_offset
        )

        if result is None:
            print(f"Machine {index}: No solution")
            continue

        prizes_won += 1
        total_tokens += result["tokens"]

        print(
            f"Machine {index}: "
            f"A = {result['a']}, "
            f"B = {result['b']}, "
            f"Tokens = {result['tokens']}"
        )

    print("-" * 65)
    print(f"Prizes won: {prizes_won}")
    print(f"Total tokens: {total_tokens}")

    return total_tokens


def main():
    machines = read_machines(INPUT_FILE)

    print(f"Found {len(machines)} claw machines")

    part1 = solve_part(machines, 1)
    part2 = solve_part(machines, 2)

    print("\n" + "=" * 65)
    print("FINAL RESULTS")
    print("=" * 65)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
