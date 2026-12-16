
from pathlib import Path
from math import isqrt


INPUT_FILE = Path("2018/Day19/input.txt")


def parse_input():
    instructions = []
    ip_register = None

    with INPUT_FILE.open("r") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            if line.startswith("#ip"):
                ip_register = int(line.split()[1])
                continue

            parts = line.split()

            instructions.append((
                parts[0],
                int(parts[1]),
                int(parts[2]),
                int(parts[3])
            ))

    return ip_register, instructions


def execute(opcode, a, b, c, r):

    if opcode == "addr":
        r[c] = r[a] + r[b]
    elif opcode == "addi":
        r[c] = r[a] + b
    elif opcode == "mulr":
        r[c] = r[a] * r[b]
    elif opcode == "muli":
        r[c] = r[a] * b
    elif opcode == "banr":
        r[c] = r[a] & r[b]
    elif opcode == "bani":
        r[c] = r[a] & b
    elif opcode == "borr":
        r[c] = r[a] | r[b]
    elif opcode == "bori":
        r[c] = r[a] | b
    elif opcode == "setr":
        r[c] = r[a]
    elif opcode == "seti":
        r[c] = a
    elif opcode == "gtir":
        r[c] = int(a > r[b])
    elif opcode == "gtri":
        r[c] = int(r[a] > b)
    elif opcode == "gtrr":
        r[c] = int(r[a] > r[b])
    elif opcode == "eqir":
        r[c] = int(a == r[b])
    elif opcode == "eqri":
        r[c] = int(r[a] == b)
    elif opcode == "eqrr":
        r[c] = int(r[a] == r[b])
    else:
        raise ValueError(f"Unknown opcode: {opcode}")


def sum_of_divisors(number):
    """Calculate the sum of all positive divisors."""

    total = 0

    for i in range(1, isqrt(number) + 1):
        if number % i == 0:
            total += i

            other = number // i

            if other != i:
                total += other

    return total


def run_program(initial_r0=0):

    ip_register, instructions = parse_input()

    registers = [0] * 6
    registers[0] = initial_r0

    ip = 0
    steps = 0

    while 0 <= ip < len(instructions):

        # --------------------------------------------------
        # OPTIMIZATION
        # Detect the divisor calculation loop.
        # --------------------------------------------------

        if (
            ip == 3
            and registers[1] == 1
            and registers[5] == 1
            and registers[2] > 0
        ):
            target = registers[2]

            divisor_sum = sum_of_divisors(target)

            return {
                "register0": registers[0] + divisor_sum,
                "target": target,
                "divisor_sum": divisor_sum,
                "steps": steps,
                "optimized": True
            }

        # --------------------------------------------------
        # NORMAL CPU EXECUTION
        # --------------------------------------------------

        registers[ip_register] = ip

        opcode, a, b, c = instructions[ip]

        execute(opcode, a, b, c, registers)

        ip = registers[ip_register] + 1

        steps += 1

    return {
        "register0": registers[0],
        "target": None,
        "divisor_sum": None,
        "steps": steps,
        "optimized": False
    }


def main():

    # PART 1
    print("PART 1")
    print("=" * 40)

    result1 = run_program(initial_r0=0)

    print(f"Register 0: {result1['register0']}")
    print(f"Instructions executed: {result1['steps']}")

    if result1["optimized"]:
        print(f"Target number: {result1['target']}")
        print(f"Sum of divisors: {result1['divisor_sum']}")

    # PART 2
    print()
    print("PART 2")
    print("=" * 40)

    result2 = run_program(initial_r0=1)

    print(f"Register 0: {result2['register0']}")
    print(f"Instructions executed: {result2['steps']}")

    if result2["optimized"]:
        print(f"Target number: {result2['target']}")
        print(f"Sum of divisors: {result2['divisor_sum']}")


if __name__ == "__main__":
    main()
