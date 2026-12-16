
import re
from collections import deque


def apply_button(value, button, max_value=None):
    if button.isdigit():
        if value == 0:
            result = int(button)
        else:
            result = int(str(value) + button)

    elif button.startswith("*"):
        result = value * int(button[1:])

    elif button.startswith("/"):
        result = value // int(button[1:])

    elif "->" in button:
        old, new = button.split("->")
        result = int(str(value).replace(old, new))

    elif button == "oct":
        result = int(oct(value)[2:])

    elif button == "bksp":
        if value < 10:
            result = 0
        else:
            result = value // 10

    else:
        raise ValueError(f"Unknown button: [{button}]")

    # Part 2: The screen cannot display more than four digits.
    # If an operation exceeds the limit, the button does nothing.
    if max_value is not None and result > max_value:
        return value

    return result


def find_reachable_part1(buttons, max_presses=3):
    reachable = {0}
    current = {0}

    for _ in range(max_presses):
        next_values = set()

        for value in current:
            for button in buttons:
                next_values.add(apply_button(value, button))

        reachable.update(next_values)
        current = next_values

    return reachable


def find_reachable_part2(buttons, max_value=9999):
    reachable = {0}
    queue = deque([0])

    while queue:
        value = queue.popleft()

        for button in buttons:
            new_value = apply_button(
                value,
                button,
                max_value
            )

            if new_value not in reachable:
                reachable.add(new_value)
                queue.append(new_value)

    return reachable


def main():
    input_file = "2026/Day05/input.txt"

    try:
        with open(input_file, "r") as file:
            content = file.read()

        buttons = re.findall(r"\[([^\]]+)\]", content)

        if not buttons:
            print("No buttons found in input file.")
            return

        print(f"Buttons found: {len(buttons)}")
        print(f"Buttons: {' '.join('[' + b + ']' for b in buttons)}")

        # Validate buttons
        for button in buttons:
            if not (
                button.isdigit()
                or re.fullmatch(r"\*\d+", button)
                or re.fullmatch(r"/[1-9]\d*", button)
                or re.fullmatch(r"\d->\d", button)
                or button in ("oct", "bksp")
            ):
                print(f"Invalid button: [{button}]")
                return

        # Part 1
        part1_reachable = find_reachable_part1(buttons, 3)
        part1_total = sum(part1_reachable)

        # Part 2
        part2_reachable = find_reachable_part2(buttons, 9999)
        part2_total = sum(part2_reachable)

        print("\n================================")
        print("FANCY MICROWAVE RESULTS")
        print("================================")

        print("\nPART 1")
        print("--------------------------------")
        print(f"Distinct numbers: {len(part1_reachable)}")
        print(f"Sum of reachable numbers: {part1_total}")

        print("\nPART 2")
        print("--------------------------------")
        print(f"Distinct numbers: {len(part2_reachable)}")
        print(f"Sum of reachable numbers: {part2_total}")

        print("\n================================")

    except FileNotFoundError:
        print(f"Error: {input_file} was not found.")


if __name__ == "__main__":
    main()
