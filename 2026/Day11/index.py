
import re
from pathlib import Path


INPUT_FILE = Path("2026/Day11/input.txt")
ITEM_NUMBER = 2026


def parse_instruction(line):
    """
    Parse an instruction into:
        operation: ADD or SUBTRACT
        value: integer
        condition: None or (operator, integer)
    """

    pattern = (
        r"acc\s*=\s*"
        r"(?:acc\s*\+\s*(-?\d+)|(-?\d+)\s*-\s*acc)"
        r"(?:\s+if\s+acc\s*(<|>)\s*(-?\d+))?"
    )

    match = re.fullmatch(pattern, line.strip())

    if not match:
        raise ValueError(f"Invalid instruction: {line}")

    add_value, subtract_value, operator, condition_value = match.groups()

    if add_value is not None:
        operation = "ADD"
        value = int(add_value)
    else:
        operation = "SUBTRACT"
        value = int(subtract_value)

    condition = None

    if operator is not None:
        condition = (operator, int(condition_value))

    return operation, value, condition


def load_instructions(filename):
    """Load and parse all instructions."""

    instructions = []

    for line_number, line in enumerate(
        filename.read_text(encoding="utf-8").splitlines(),
        start=1
    ):
        line = line.strip()

        if not line:
            continue

        try:
            instructions.append(parse_instruction(line))
        except ValueError as error:
            raise ValueError(
                f"Error on line {line_number}: {error}"
            ) from error

    return instructions


# ---------------------------------------------------------
# PART 1
# ---------------------------------------------------------

def execute_instruction(acc, instruction):
    """Execute one instruction."""

    operation, value, condition = instruction

    if condition is not None:
        operator, limit = condition

        if operator == "<" and not acc < limit:
            return acc

        if operator == ">" and not acc > limit:
            return acc

    if operation == "ADD":
        return acc + value

    return value - acc


def solve_part1(instructions, initial_value):
    """Run the program forwards."""

    acc = initial_value

    for instruction in instructions:
        acc = execute_instruction(acc, instruction)

    return acc


# ---------------------------------------------------------
# PART 2 - INTERVAL OPERATIONS
# ---------------------------------------------------------

def merge_intervals(intervals):
    """
    Merge overlapping or adjacent integer intervals.

    Each interval is represented as:
        (minimum, maximum)

    None represents an infinite boundary.
    """

    if not intervals:
        return []

    intervals.sort(
        key=lambda interval: (
            float("-inf") if interval[0] is None else interval[0]
        )
    )

    merged = []

    for current in intervals:
        low, high = current

        if not merged:
            merged.append([low, high])
            continue

        previous = merged[-1]
        previous_high = previous[1]

        if previous_high is None:
            continue

        if low is None or low <= previous_high + 1:
            if high is None or (
                previous_high is not None and high > previous_high
            ):
                previous[1] = high
        else:
            merged.append([low, high])

    return [(low, high) for low, high in merged]


def intersect_intervals(intervals, domain):
    """Intersect intervals with a specified domain."""

    domain_low, domain_high = domain
    result = []

    for low, high in intervals:

        if domain_low is None:
            new_low = low
        elif low is None:
            new_low = domain_low
        else:
            new_low = max(low, domain_low)

        if domain_high is None:
            new_high = high
        elif high is None:
            new_high = domain_high
        else:
            new_high = min(high, domain_high)

        if (
            new_low is None
            or new_high is None
            or new_low <= new_high
        ):
            result.append((new_low, new_high))

    return result


def reverse_operation(intervals, instruction):
    """
    Calculate all possible previous accumulator values.

    Forward operations:

        acc = acc + X
        acc = X - acc

    Reverse operations:

        previous = result - X
        previous = X - result
    """

    operation, value, condition = instruction

    reversed_intervals = []

    for low, high in intervals:

        if operation == "ADD":
            new_low = None if low is None else low - value
            new_high = None if high is None else high - value

        else:
            new_low = None if high is None else value - high
            new_high = None if low is None else value - low

        reversed_intervals.append((new_low, new_high))

    return reversed_intervals


def reverse_instruction(intervals, instruction):
    """
    Find all previous values that produce a value
    contained in the supplied intervals.
    """

    operation, value, condition = instruction

    # No condition: every value executes the operation.
    if condition is None:
        return merge_intervals(
            reverse_operation(intervals, instruction)
        )

    operator, limit = condition

    # Determine the condition's true and false domains.
    if operator == "<":
        true_domain = (None, limit - 1)
        false_domain = (limit, None)

    else:
        true_domain = (limit + 1, None)
        false_domain = (None, limit)

    # Values where the instruction executes.
    executed = reverse_operation(intervals, instruction)
    executed = intersect_intervals(executed, true_domain)

    # Values where the instruction is skipped.
    skipped = intersect_intervals(intervals, false_domain)

    # Combine both possibilities.
    return merge_intervals(executed + skipped)


# ---------------------------------------------------------
# PART 2 - COMPLETE SOLUTION
# ---------------------------------------------------------

def count_interval_values(intervals):
    """Count all integers represented by the intervals."""

    total = 0

    for low, high in intervals:

        if low is None or high is None:
            raise ValueError(
                "The solution contains an infinite interval."
            )

        total += high - low + 1

    return total


def solve_part2(instructions, target):
    """
    Work backwards through the program.

    Find every possible starting accumulator value
    that produces the requested final value.
    """

    # Initially, the only acceptable final value is the target.
    possible_values = [(target, target)]

    # Reverse all instructions.
    for instruction in reversed(instructions):
        possible_values = reverse_instruction(
            possible_values,
            instruction
        )

        if not possible_values:
            break

    return possible_values


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():

    instructions = load_instructions(INPUT_FILE)

    print("=" * 50)
    print("WAREHOUSE LOGISTICS SOFTWARE")
    print("=" * 50)

    print(f"Instructions: {len(instructions)}")
    print(f"Target item number: {ITEM_NUMBER}")

    # Part 1
    print()
    print("PART 1")
    print("-" * 50)

    location_id = solve_part1(instructions, ITEM_NUMBER)

    print(f"Initial item number: {ITEM_NUMBER}")
    print(f"Location ID: {location_id}")

    # Part 2
    print()
    print("PART 2")
    print("-" * 50)

    possible_locations = solve_part2(
        instructions,
        ITEM_NUMBER
    )

    total = count_interval_values(possible_locations)

    print(f"Target item number: {ITEM_NUMBER}")
    print(f"Number of possible location IDs: {total}")

    print()
    print("Location ID ranges:")

    for low, high in possible_locations:

        if low == high:
            print(f"  {low}")
        else:
            print(f"  {low} - {high}")

    print()
    print("=" * 50)
    print(f"PART 1 RESULT: {location_id}")
    print(f"PART 2 RESULT: {total}")
    print("=" * 50)


if __name__ == "__main__":
    main()
