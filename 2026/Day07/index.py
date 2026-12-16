
import re
from fractions import Fraction


INPUT_FILE = "2026/Day07/input.txt"


def parse_instructions(filename):
    instructions = []
    names = set()

    with open(filename, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, 1):
            line = line.strip()

            if not line:
                continue

            # X is at 123,456
            match = re.fullmatch(
                r"([A-Z]+) is at (-?\d+),(-?\d+)", line
            )

            if match:
                name, x, y = match.groups()
                instructions.append(("absolute", name, int(x), int(y)))
                names.add(name)
                continue

            # Y is +17,-161 from X
            match = re.fullmatch(
                r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)",
                line
            )

            if match:
                name, dx, dy, reference = match.groups()
                instructions.append((
                    "relative", name, reference, int(dx), int(dy)
                ))
                names.update((name, reference))
                continue

            # Z is between X and Y
            match = re.fullmatch(
                r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line
            )

            if match:
                name, first, second = match.groups()
                instructions.append(("between", name, first, second))
                names.update((name, first, second))
                continue

            raise ValueError(
                f"Invalid instruction on line {line_number}: {line}"
            )

    return instructions, sorted(names)


def build_equations(instructions, name_index, coordinate):
    equations = []

    for instruction in instructions:
        kind = instruction[0]
        row = {}
        rhs = 0

        if kind == "absolute":
            _, name, x, y = instruction
            row[name_index[name]] = 1
            rhs = x if coordinate == 0 else y

        elif kind == "relative":
            _, name, reference, dx, dy = instruction
            row[name_index[name]] = 1
            row[name_index[reference]] = (
                row.get(name_index[reference], 0) - 1
            )
            rhs = dx if coordinate == 0 else dy

        elif kind == "between":
            _, name, first, second = instruction
            row[name_index[name]] = 2
            row[name_index[first]] = (
                row.get(name_index[first], 0) - 1
            )
            row[name_index[second]] = (
                row.get(name_index[second], 0) - 1
            )

        row = {
            variable: Fraction(coefficient)
            for variable, coefficient in row.items()
            if coefficient != 0
        }

        row[-1] = Fraction(rhs)
        equations.append(row)

    return equations


def solve_linear_system(equations):
    pivots = {}

    for original_row in equations:
        row = dict(original_row)

        while True:
            variables = [key for key in row if key != -1]

            if not variables:
                if row.get(-1, Fraction(0)) != 0:
                    raise ValueError(
                        "The location instructions are inconsistent."
                    )
                break

            pivot = min(variables)

            if pivot in pivots:
                factor = row[pivot]
                pivot_row = pivots[pivot]

                for variable, coefficient in pivot_row.items():
                    row[variable] = (
                        row.get(variable, Fraction(0))
                        - factor * coefficient
                    )

                    if row[variable] == 0:
                        del row[variable]

            else:
                factor = row[pivot]

                for variable in list(row):
                    row[variable] /= factor

                pivots[pivot] = row
                break

    # Back-substitution, setting free variables to zero.
    values = {}
    free_dependencies = {}

    for pivot in sorted(pivots, reverse=True):
        row = pivots[pivot]
        value = row.get(-1, Fraction(0))
        dependencies = {}

        for variable, coefficient in row.items():
            if variable == -1 or variable == pivot:
                continue

            value -= coefficient * values.get(
                variable, Fraction(0)
            )

            if variable in pivots:
                for free_variable, free_coefficient in (
                    free_dependencies[variable].items()
                ):
                    dependencies[free_variable] = (
                        dependencies.get(
                            free_variable, Fraction(0)
                        )
                        - coefficient * free_coefficient
                    )
            else:
                dependencies[variable] = (
                    dependencies.get(variable, Fraction(0))
                    - coefficient
                )

        values[pivot] = value

        free_dependencies[pivot] = {
            variable: coefficient
            for variable, coefficient in dependencies.items()
            if coefficient != 0
        }

    return values, free_dependencies, len(pivots)


def solve_coordinate(instructions, names, coordinate, target_name):
    name_index = {
        name: index for index, name in enumerate(names)
    }

    equations = build_equations(
        instructions, name_index, coordinate
    )

    values, dependencies, rank = solve_linear_system(equations)

    target_index = name_index[target_name]

    if target_index not in values:
        raise ValueError(
            f"{target_name} is not uniquely determined."
        )

    if dependencies[target_index]:
        raise ValueError(
            f"{target_name} is not uniquely determined."
        )

    result = values[target_index]

    if result.denominator != 1:
        raise ValueError(
            f"{target_name} has a non-integer coordinate: {result}"
        )

    return int(result), rank


def main():
    try:
        instructions, names = parse_instructions(INPUT_FILE)

        # Part 1: SHOVEL
        shovel_x, rank_x = solve_coordinate(
            instructions, names, 0, "SHOVEL"
        )

        shovel_y, rank_y = solve_coordinate(
            instructions, names, 1, "SHOVEL"
        )

        # Part 2: X
        x_x, _ = solve_coordinate(
            instructions, names, 0, "X"
        )

        x_y, _ = solve_coordinate(
            instructions, names, 1, "X"
        )

        print("================================")
        print("VOLCANO LOCATION RESULTS")
        print("================================")

        print(f"Instructions: {len(instructions)}")
        print(f"Locations: {len(names)}")
        print(f"Equation rank: {rank_x} / {len(names)}")

        print("\nPART 1")
        print("--------------------------------")
        print(f"SHOVEL coordinates: {shovel_x},{shovel_y}")

        print("\nPART 2")
        print("--------------------------------")
        print(f"X coordinates: {x_x},{x_y}")

        print("\n================================")

    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} was not found.")

    except ValueError as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
