
INPUT_FILE = "2024/Day22/input.txt"

MODULO = 16777216
ITERATIONS = 2000


def next_secret(secret):
    # Step 1: Multiply by 64, mix and prune
    secret = (secret ^ (secret * 64)) % MODULO

    # Step 2: Divide by 32, mix and prune
    secret = (secret ^ (secret // 32)) % MODULO

    # Step 3: Multiply by 2048, mix and prune
    secret = (secret ^ (secret * 2048)) % MODULO

    return secret


def generate_secrets(initial_secret, iterations=ITERATIONS):
    secret = initial_secret

    for _ in range(iterations):
        secret = next_secret(secret)

    return secret


def solve_part1(buyers):
    total = 0

    for buyer in buyers:
        final_secret = generate_secrets(buyer)
        total += final_secret

        print(f"{buyer}: {final_secret}")

    print("-" * 45)
    print(f"Part 1 - Sum of final secrets: {total}")

    return total


def solve_part2(buyers):
    # Total bananas earned for each four-change sequence
    sequence_totals = {}

    for buyer in buyers:
        secret = buyer
        previous_price = secret % 10

        changes = []
        buyer_sequences = set()

        for _ in range(ITERATIONS):
            secret = next_secret(secret)
            price = secret % 10

            change = price - previous_price
            previous_price = price

            changes.append(change)

            # We need four consecutive price changes
            if len(changes) >= 4:
                sequence = tuple(changes[-4:])

                # Only sell once per buyer for each sequence
                if sequence not in buyer_sequences:
                    buyer_sequences.add(sequence)

                    sequence_totals[sequence] = (
                        sequence_totals.get(sequence, 0) + price
                    )

    # Find the sequence producing the most bananas
    best_sequence = max(
        sequence_totals,
        key=sequence_totals.get
    )

    best_bananas = sequence_totals[best_sequence]

    print()
    print(f"Part 2 - Best sequence: {best_sequence}")
    print(f"Part 2 - Maximum bananas: {best_bananas}")

    return best_bananas


def main():
    with open(INPUT_FILE, "r") as file:
        buyers = [
            int(line.strip())
            for line in file
            if line.strip()
        ]

    print("PART 1")
    print("=" * 45)

    part1 = solve_part1(buyers)

    print()
    print("PART 2")
    print("=" * 45)

    part2 = solve_part2(buyers)

    print()
    print("FINAL RESULTS")
    print("=" * 45)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
