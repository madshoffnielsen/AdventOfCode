
import re
from math import isqrt


INPUT_FILE = "2026/Day08/input.txt"
PART2_OFFSET = 100_000_000_000_000


def parse_input(filename):
    """Read seed, password start and password length."""

    with open(filename, "r", encoding="utf-8") as file:
        content = file.read()

    seed_match = re.search(r"Seed:\s*(\S+)", content, re.IGNORECASE)
    start_match = re.search(
        r"Password start:\s*(\d+)", content, re.IGNORECASE
    )
    length_match = re.search(
        r"Password length:\s*(\d+)", content, re.IGNORECASE
    )

    if seed_match and start_match and length_match:
        return (
            seed_match.group(1),
            int(start_match.group(1)),
            int(length_match.group(1))
        )

    lines = [line.strip() for line in content.splitlines() if line.strip()]

    if len(lines) == 3:
        return lines[0], int(lines[1]), int(lines[2])

    raise ValueError("Could not parse input file.")


def find_step(position, seed_length):
    """
    Find the step where a given 1-based position was appended.

    Length after step N:
        seed_length + N * (N + 1) // 2
    """

    distance = position - seed_length

    # Initial estimate using the quadratic formula
    n = (isqrt(1 + 8 * distance) - 1) // 2

    while seed_length + n * (n + 1) // 2 < position:
        n += 1

    while n > 0 and seed_length + (n - 1) * n // 2 >= position:
        n -= 1

    return n


def get_character(seed, position):
    """
    Find the character at a 1-based position without generating
    the extended string.

    Each appended character is mapped back to its source position.
    """

    seed_length = len(seed)

    if position < 1:
        raise ValueError("Position must be at least 1.")

    while position > seed_length:

        step = find_step(position, seed_length)

        previous_length = (
            seed_length + (step - 1) * step // 2
        )

        # Position within the newly appended block
        offset = position - previous_length - 1

        # The appended block is the reversed source substring.
        # Map the position back to the original string.
        position = 2 * step + previous_length - position

        # Check that the source position existed in the previous step
        if position > previous_length:
            raise ValueError(
                f"Invalid source position at step {step}. "
                "Check the seed length and puzzle instructions."
            )

    return seed[position - 1]


def generate_password(seed, password_start, password_length):
    """Extract a password using random access."""

    return "".join(
        get_character(seed, position)
        for position in range(
            password_start,
            password_start + password_length
        )
    )


def main():
    seed, password_start, password_length = parse_input(INPUT_FILE)

    print("Seed:", seed)
    print("Password start:", password_start)
    print("Password length:", password_length)

    # Part 1
    password1 = generate_password(
        seed,
        password_start,
        password_length
    )

    print()
    print("Part 1:", password1)

    # Part 2
    password_start_part2 = password_start + PART2_OFFSET

    password2 = generate_password(
        seed,
        password_start_part2,
        password_length
    )

    print("Part 2 start:", password_start_part2)
    print("Part 2:", password2)


if __name__ == "__main__":
    main()
