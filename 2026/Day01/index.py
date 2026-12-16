
from collections import Counter

def main():
    try:
        # Read values from input.txt
        with open("2026/Day01/input.txt", "r") as file:
            values = [int(line.strip()) for line in file if line.strip()]

        if not values:
            print("Input file is empty.")
            return

        # Count occurrences of each value
        counts = Counter(values)

        if len(counts) < 3:
            print("Not enough unique values. At least 3 are required.")
            return

        # Find 3 most common values
        most_common = counts.most_common(3)

        # Find 3 least common values
        least_common = counts.most_common()[:-4:-1]

        # Display 3 most common values
        print("Top 3 most common values:\n")

        result_most = 1

        for value, count in most_common:
            print(f"Value: {value} | Occurrences: {count}")
            result_most *= value

        print("\n----------------------------")
        print(f"Result: {result_most}")

        # Display 3 least common values
        print("\nTop 3 least common values:\n")

        result_least = 1

        for value, count in least_common:
            print(f"Value: {value} | Occurrences: {count}")
            result_least *= value

        print("\n----------------------------")
        print(f"Result: {result_least}")

    except FileNotFoundError:
        print("Error: 2026/Day01/input.txt was not found.")

    except ValueError:
        print("Error: All values must be integers.")

if __name__ == "__main__":
    main()
