
from pathlib import Path
from functools import lru_cache


def load_input(filename):
    text = Path(filename).read_text(encoding="utf-8").strip()

    patterns_section, designs_section = text.split("\n\n", 1)

    patterns = [
        pattern.strip()
        for pattern in patterns_section.split(",")
    ]

    designs = [
        design.strip()
        for design in designs_section.splitlines()
        if design.strip()
    ]

    return patterns, designs


def count_ways(design, patterns):

    @lru_cache(maxsize=None)
    def count(position):
        # Entire design has been matched.
        if position == len(design):
            return 1

        total = 0

        # Try every available towel pattern.
        for pattern in patterns:
            if design.startswith(pattern, position):
                total += count(position + len(pattern))

        return total

    return count(0)


def solve_part1(patterns, designs):
    possible = 0

    for design in designs:
        if count_ways(design, patterns) > 0:
            possible += 1

    return possible


def solve_part2(patterns, designs):
    total = 0

    for design in designs:
        total += count_ways(design, patterns)

    return total


def main():
    filename = "2024/Day19/input.txt"

    patterns, designs = load_input(filename)

    part1 = solve_part1(patterns, designs)
    part2 = solve_part2(patterns, designs)

    print("Advent of Code 2024 - Day 19")
    print("=" * 40)

    print(f"Available patterns: {len(patterns)}")
    print(f"Total designs: {len(designs)}")

    print("\nPart 1:")
    print(part1)

    print("\nPart 2:")
    print(part2)


if __name__ == "__main__":
    main()
