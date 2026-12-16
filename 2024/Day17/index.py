
import re
from pathlib import Path


def load_input(filename):
    text = Path(filename).read_text(encoding="utf-8")

    registers = {
        name: int(value)
        for name, value in re.findall(
            r"Register ([ABC]): (\d+)", text
        )
    }

    program_match = re.search(r"Program: ([\d,]+)", text)
    program = [int(x) for x in program_match.group(1).split(",")]

    return registers, program


def run_program(registers, program, initial_a=None):
    A = registers["A"] if initial_a is None else initial_a
    B = registers["B"]
    C = registers["C"]

    ip = 0
    output = []

    def combo(operand):
        if operand <= 3:
            return operand
        elif operand == 4:
            return A
        elif operand == 5:
            return B
        elif operand == 6:
            return C
        else:
            raise ValueError(f"Invalid combo operand: {operand}")

    while ip < len(program):
        if ip + 1 >= len(program):
            break

        opcode = program[ip]
        operand = program[ip + 1]

        jumped = False

        if opcode == 0:  # adv
            A //= 2 ** combo(operand)

        elif opcode == 1:  # bxl
            B ^= operand

        elif opcode == 2:  # bst
            B = combo(operand) % 8

        elif opcode == 3:  # jnz
            if A != 0:
                ip = operand
                jumped = True

        elif opcode == 4:  # bxc
            B ^= C

        elif opcode == 5:  # out
            output.append(combo(operand) % 8)

        elif opcode == 6:  # bdv
            B = A // (2 ** combo(operand))

        elif opcode == 7:  # cdv
            C = A // (2 ** combo(operand))

        else:
            raise ValueError(f"Unknown opcode: {opcode}")

        if not jumped:
            ip += 2

    return output


def solve_part1(registers, program):
    output = run_program(registers, program)

    return ",".join(map(str, output))


def solve_part2(registers, program):
    candidates = {0}

    # Work backwards through the expected output.
    for length in range(1, len(program) + 1):

        expected = program[-length:]
        next_candidates = set()

        for candidate in candidates:

            # Try all possible 3-bit values.
            for digit in range(8):

                a = (candidate << 3) | digit

                output = run_program(
                    registers,
                    program,
                    initial_a=a
                )

                # Keep candidates matching the required suffix.
                if output == expected:
                    next_candidates.add(a)

        candidates = next_candidates

        if not candidates:
            raise ValueError(
                f"No solution found at output length {length}"
            )

    # Return the lowest positive solution.
    valid = [a for a in candidates if a > 0]

    if not valid:
        raise ValueError("No positive solution found")

    return min(valid)


def main():
    filename = "2024/Day17/input.txt"

    registers, program = load_input(filename)

    print("Advent of Code 2024 - Day 17")
    print("=" * 40)

    # Part 1
    part1 = solve_part1(registers, program)

    print("\nPart 1:")
    print(part1)

    # Part 2
    part2 = solve_part2(registers, program)

    print("\nPart 2:")
    print(part2)


if __name__ == "__main__":
    main()
