
def count_squares_part1(grid):
    """Count grid-aligned squares only."""

    height = len(grid)
    width = len(grid[0])

    square_count = 0

    # Check every possible square size
    for size in range(1, min(width, height)):

        # Check every possible top-left corner
        for y in range(height - size):
            for x in range(width - size):

                if (
                    grid[y][x] == "#" and
                    grid[y][x + size] == "#" and
                    grid[y + size][x] == "#" and
                    grid[y + size][x + size] == "#"
                ):
                    square_count += 1

    return square_count


def count_squares_part2(grid):
    """Count all squares, including rotated squares."""

    height = len(grid)
    width = len(grid[0])

    # Store all tree positions
    trees = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if grid[y][x] == "#"
    }

    square_count = 0

    # Check every pair of trees as potential adjacent corners
    for x1, y1 in trees:
        for x2, y2 in trees:

            dx = x2 - x1
            dy = y2 - y1

            # Ignore identical points
            if dx == 0 and dy == 0:
                continue

            # Rotate vector 90 degrees
            corner1 = (x1 - dy, y1 + dx)
            corner2 = (x2 - dy, y2 + dx)

            # Check whether both calculated corners contain trees
            if corner1 in trees and corner2 in trees:
                square_count += 1

    # Each square is counted four times
    return square_count // 4


def main():
    try:
        # Read input map
        with open("2026/Day03/input.txt", "r") as file:
            grid = [line.strip() for line in file if line.strip()]

        if not grid:
            print("Input file is empty.")
            return

        # Validate grid
        width = len(grid[0])

        if any(len(row) != width for row in grid):
            print("Error: Map rows must all have the same width.")
            return

        if any(c not in ".#" for row in grid for c in row):
            print("Error: Map contains invalid characters.")
            return

        # Part 1: Grid-aligned squares
        part1 = count_squares_part1(grid)

        # Part 2: All squares, including rotated
        part2 = count_squares_part2(grid)

        # Display results
        print(f"Part 1 - Grid-aligned squares: {part1}")
        print(f"Part 2 - All squares (including rotated): {part2}")

    except FileNotFoundError:
        print("Error: 2026/Day03/input.txt was not found.")


if __name__ == "__main__":
    main()
