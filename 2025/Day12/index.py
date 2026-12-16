
import re

INPUT_FILE = "2025/Day12/input.txt"


def parse_input(filename):
    shapes = {}
    regions = []

    with open(filename, "r", encoding="utf-8") as f:
        lines = f.readlines()

    current_shape = None

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Shape definition
        match = re.fullmatch(r"(\d+):", line)

        if match:
            current_shape = int(match.group(1))
            shapes[current_shape] = 0
            continue

        # Region definition
        match = re.fullmatch(r"(\d+)x(\d+):\s*(.*)", line)

        if match:
            current_shape = None

            width = int(match.group(1))
            height = int(match.group(2))
            quantities = list(map(int, match.group(3).split()))

            regions.append((width, height, quantities))
            continue

        # Shape contents
        if current_shape is not None:
            shapes[current_shape] += line.count("#")

    return shapes, regions


def main():
    shapes, regions = parse_input(INPUT_FILE)

    possible = 0

    print(f"Loaded {len(shapes)} shapes")
    print(f"Loaded {len(regions)} regions")
    print()

    for i, (width, height, quantities) in enumerate(regions, 1):

        required_area = sum(
            shapes[shape_id] * quantity
            for shape_id, quantity in enumerate(quantities)
        )

        available_area = width * height

        if required_area <= available_area:
            possible += 1
            result = "YES"
        else:
            result = "NO"

        print(
            f"Region {i:4}: {result} | "
            f"Required: {required_area:5} | "
            f"Available: {available_area:5}"
        )

    print()
    print("=" * 50)
    print(f"Regions checked: {len(regions)}")
    print(f"Regions that fit: {possible}")
    print("=" * 50)


if __name__ == "__main__":
    main()
