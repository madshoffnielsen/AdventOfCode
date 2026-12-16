
from pathlib import Path
from collections import deque


INPUT_FILE = Path("2024/Day15/input.txt")

DIRECTIONS = {
    "^": (-1, 0),
    "v": (1, 0),
    "<": (0, -1),
    ">": (0, 1),
}


def read_input():
    content = INPUT_FILE.read_text().strip()
    warehouse_text, moves_text = content.split("\n\n", 1)

    warehouse = [list(line) for line in warehouse_text.splitlines()]
    moves = "".join(moves_text.split())

    return warehouse, moves


def find_robot(warehouse):
    for r, row in enumerate(warehouse):
        for c, tile in enumerate(row):
            if tile == "@":
                return r, c

    raise ValueError("Robot not found in warehouse")


# --------------------------------------------------
# PART 1
# --------------------------------------------------

def simulate_part1(warehouse, moves):
    warehouse = [row[:] for row in warehouse]
    robot_r, robot_c = find_robot(warehouse)

    height = len(warehouse)
    width = len(warehouse[0])

    for move in moves:
        dr, dc = DIRECTIONS[move]

        next_r = robot_r + dr
        next_c = robot_c + dc

        tile = warehouse[next_r][next_c]

        # Wall: movement is blocked
        if tile == "#":
            continue

        # Empty space: move robot
        if tile == ".":
            warehouse[robot_r][robot_c] = "."
            warehouse[next_r][next_c] = "@"

            robot_r, robot_c = next_r, next_c
            continue

        # Box: find the first non-box tile
        if tile == "O":
            check_r = next_r
            check_c = next_c

            while warehouse[check_r][check_c] == "O":
                check_r += dr
                check_c += dc

            # Cannot push boxes into a wall
            if warehouse[check_r][check_c] == "#":
                continue

            # Move the farthest box into the empty space
            warehouse[check_r][check_c] = "O"

            # Move robot into the first box's position
            warehouse[next_r][next_c] = "@"
            warehouse[robot_r][robot_c] = "."

            robot_r, robot_c = next_r, next_c

    return warehouse


def calculate_gps_part1(warehouse):
    total = 0

    for r, row in enumerate(warehouse):
        for c, tile in enumerate(row):
            if tile == "O":
                total += 100 * r + c

    return total


# --------------------------------------------------
# PART 2
# --------------------------------------------------

def expand_warehouse(warehouse):
    expanded = []

    for row in warehouse:
        new_row = []

        for tile in row:
            if tile == "#":
                new_row.extend(["#", "#"])
            elif tile == "O":
                new_row.extend(["[", "]"])
            elif tile == ".":
                new_row.extend([".", "."])
            elif tile == "@":
                new_row.extend(["@", "."])

        expanded.append(new_row)

    return expanded


def get_box_left(warehouse, r, c):
    """
    Return the left coordinate of a wide box.

    '[' is the left half.
    ']' is the right half.
    """
    if warehouse[r][c] == "[":
        return r, c

    if warehouse[r][c] == "]":
        return r, c - 1

    raise ValueError("Position does not contain a box")


def simulate_part2(warehouse, moves):
    warehouse = expand_warehouse(warehouse)

    robot_r, robot_c = find_robot(warehouse)

    for move in moves:
        dr, dc = DIRECTIONS[move]

        next_r = robot_r + dr
        next_c = robot_c + dc

        tile = warehouse[next_r][next_c]

        # Wall: movement is blocked
        if tile == "#":
            continue

        # Empty space: move robot
        if tile == ".":
            warehouse[robot_r][robot_c] = "."
            warehouse[next_r][next_c] = "@"

            robot_r, robot_c = next_r, next_c
            continue

        # Wide box: discover every box that must move
        if tile in ("[", "]"):

            first_box = get_box_left(warehouse, next_r, next_c)

            boxes_to_move = {first_box}
            queue = deque([first_box])

            blocked = False

            while queue and not blocked:
                box_r, box_c = queue.popleft()

                # Check both destination cells of this box
                destination_cells = [
                    (box_r + dr, box_c + dc),
                    (box_r + dr, box_c + 1 + dc),
                ]

                for dest_r, dest_c in destination_cells:
                    dest_tile = warehouse[dest_r][dest_c]

                    # A wall blocks the entire push
                    if dest_tile == "#":
                        blocked = True
                        break

                    # Empty space requires no additional movement
                    if dest_tile == ".":
                        continue

                    # Another box must also be moved
                    if dest_tile in ("[", "]"):
                        other_box = get_box_left(
                            warehouse, dest_r, dest_c
                        )

                        # Ignore the current box itself
                        if other_box == (box_r, box_c):
                            continue

                        if other_box not in boxes_to_move:
                            boxes_to_move.add(other_box)
                            queue.append(other_box)

            # If any box is blocked, nothing moves
            if blocked:
                continue

            # Clear all old box positions first
            for box_r, box_c in boxes_to_move:
                warehouse[box_r][box_c] = "."
                warehouse[box_r][box_c + 1] = "."

            # Move all boxes to their new positions
            for box_r, box_c in boxes_to_move:
                new_r = box_r + dr
                new_c = box_c + dc

                warehouse[new_r][new_c] = "["
                warehouse[new_r][new_c + 1] = "]"

            # Move the robot into the first box's old position
            warehouse[robot_r][robot_c] = "."
            warehouse[next_r][next_c] = "@"

            robot_r, robot_c = next_r, next_c

    return warehouse


def calculate_gps_part2(warehouse):
    total = 0

    for r, row in enumerate(warehouse):
        for c, tile in enumerate(row):
            # Only count the left half of each wide box
            if tile == "[":
                total += 100 * r + c

    return total


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    warehouse, moves = read_input()

    # Part 1
    result_part1 = simulate_part1(warehouse, moves)
    gps_part1 = calculate_gps_part1(result_part1)

    # Part 2
    result_part2 = simulate_part2(warehouse, moves)
    gps_part2 = calculate_gps_part2(result_part2)

    print("Advent of Code 2024 - Day 15")
    print("--------------------------------")
    print(f"Part 1: {gps_part1}")
    print(f"Part 2: {gps_part2}")


if __name__ == "__main__":
    main()
