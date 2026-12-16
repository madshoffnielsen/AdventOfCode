
def minimum_instructions(barcode):
    length = len(barcode)

    if length == 0:
        return 0

    # Test possible instruction sequence lengths.
    for period in range(1, length + 1):
        pattern = [None] * period
        valid = True

        for i, color in enumerate(barcode):
            if color == "?":
                continue

            position = i % period

            if pattern[position] is None:
                pattern[position] = color
            elif pattern[position] != color:
                valid = False
                break

        if valid:
            return period

    return length


def main():
    input_file = "2026/Day04/input.txt"

    try:
        with open(input_file, "r") as file:
            content = file.read()

        # PART 1: Process each barcode separately.
        barcodes = [
            line.strip().lower()
            for line in content.splitlines()
            if line.strip()
        ]

        if not barcodes:
            print("Input file is empty.")
            return

        # Validate input.
        allowed_characters = set("roygbv?")

        for barcode in barcodes:
            if not set(barcode).issubset(allowed_characters):
                print(f"Invalid barcode: {barcode}")
                return

        # Calculate Part 1.
        part1_total = sum(
            minimum_instructions(barcode)
            for barcode in barcodes
        )

        # PART 2: Remove all whitespace to create one giant barcode.
        giant_barcode = "".join(content.split()).lower()

        if not set(giant_barcode).issubset(allowed_characters):
            print("Invalid characters in giant barcode.")
            return

        # Calculate Part 2.
        part2_total = minimum_instructions(giant_barcode)

        # Display results.
        print("============================")
        print("BARCODE PRINTER RESULTS")
        print("============================")

        print("\nPART 1")
        print(f"Total barcodes: {len(barcodes)}")
        print(f"Required instructions: {part1_total}")

        print("\nPART 2")
        print(f"Giant barcode length: {len(giant_barcode)}")
        print(f"Required instructions: {part2_total}")

        print("============================")

    except FileNotFoundError:
        print(f"Error: {input_file} was not found.")


if __name__ == "__main__":
    main()
