
import itertools
import re
from collections import deque
from pathlib import Path


INPUT_FILE = Path(__file__).parent / "input.txt"


# ============================================================
# INTCODE COMPUTER
# ============================================================

class Intcode:
    def __init__(self, program):
        self.memory = {i: v for i, v in enumerate(program)}
        self.ip = 0
        self.relative_base = 0
        self.inputs = deque()
        self.outputs = []
        self.halted = False

    def read(self, address):
        if address < 0:
            raise ValueError("Negative memory address")
        return self.memory.get(address, 0)

    def write(self, address, value):
        if address < 0:
            raise ValueError("Negative memory address")
        self.memory[address] = value

    def get_parameter(self, offset, mode):
        value = self.read(self.ip + offset)

        if mode == 0:
            return self.read(value)
        elif mode == 1:
            return value
        elif mode == 2:
            return self.read(self.relative_base + value)

        raise ValueError(f"Invalid parameter mode: {mode}")

    def get_address(self, offset, mode):
        value = self.read(self.ip + offset)

        if mode == 0:
            return value
        elif mode == 2:
            return self.relative_base + value

        raise ValueError(f"Invalid write mode: {mode}")

    def run(self):
        while not self.halted:
            instruction = self.read(self.ip)
            opcode = instruction % 100

            modes = [
                (instruction // 100) % 10,
                (instruction // 1000) % 10,
                (instruction // 10000) % 10
            ]

            if opcode == 99:
                self.halted = True
                break

            elif opcode in (1, 2, 7, 8):
                a = self.get_parameter(1, modes[0])
                b = self.get_parameter(2, modes[1])
                dest = self.get_address(3, modes[2])

                if opcode == 1:
                    result = a + b
                elif opcode == 2:
                    result = a * b
                elif opcode == 7:
                    result = int(a < b)
                else:
                    result = int(a == b)

                self.write(dest, result)
                self.ip += 4

            elif opcode == 3:
                if not self.inputs:
                    return

                dest = self.get_address(1, modes[0])
                self.write(dest, self.inputs.popleft())
                self.ip += 2

            elif opcode == 4:
                self.outputs.append(
                    self.get_parameter(1, modes[0])
                )
                self.ip += 2

            elif opcode in (5, 6):
                a = self.get_parameter(1, modes[0])
                b = self.get_parameter(2, modes[1])

                if (opcode == 5 and a != 0) or (
                    opcode == 6 and a == 0
                ):
                    self.ip = b
                else:
                    self.ip += 3

            elif opcode == 9:
                self.relative_base += self.get_parameter(
                    1, modes[0]
                )
                self.ip += 2

            else:
                raise ValueError(
                    f"Unknown opcode {opcode} at {self.ip}"
                )

    def send(self, command):
        self.inputs.extend(ord(c) for c in command + "\n")
        self.run()

    def get_output(self):
        result = "".join(
            chr(v) for v in self.outputs if 0 <= v < 256
        )
        self.outputs.clear()
        return result


# ============================================================
# DROID COMMUNICATION
# ============================================================

def command(droid, text):
    droid.send(text)
    return droid.get_output()


# ============================================================
# ROOM PARSING
# ============================================================

DIRECTIONS = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east"
}


DANGEROUS_ITEMS = {
    "infinite loop",
    "giant electromagnet",
    "escape pod",
    "molten lava",
    "photons"
}


def parse_room(output):
    room = {
        "name": None,
        "doors": [],
        "items": []
    }

    section = None

    for line in output.splitlines():
        line = line.strip()

        if line.startswith("== ") and line.endswith(" =="):
            room["name"] = line[3:-3]
            section = None

        elif line == "Doors here lead:":
            section = "doors"

        elif line == "Items here:":
            section = "items"

        elif line.startswith("- "):
            if section == "doors":
                room["doors"].append(line[2:])
            elif section == "items":
                room["items"].append(line[2:])

        elif not line:
            section = None

    return room


# ============================================================
# SHIP EXPLORATION - DEPTH FIRST SEARCH
# ============================================================

def explore(droid):

    rooms = {}
    connections = {}
    safe_items = []
    visited = set()

    checkpoint = None
    pressure_direction = None

    def explore_room(room, room_output):

        nonlocal checkpoint, pressure_direction

        room_name = room["name"]

        if not room_name or room_name in visited:
            return

        visited.add(room_name)
        rooms[room_name] = room

        print(f"\nExploring: {room_name}")

        # Identify security checkpoint
        if "Security Checkpoint" in room_name:
            checkpoint = room_name

        # Collect safe items
        for item in room["items"]:

            if item in DANGEROUS_ITEMS:
                print(f"  Skipping dangerous item: {item}")
                continue

            print(f"  Taking item: {item}")

            output = command(droid, f"take {item}")

            if "You take the" in output:
                safe_items.append(item)
                print(f"  Collected: {item}")
            else:
                print(f"  Could not collect: {item}")
                print(output)

        # Explore each exit
        for direction in room["doors"]:

            # Skip already mapped exits
            if direction in connections.get(room_name, {}):
                continue

            print(f"  Moving {direction}...")

            output = command(droid, direction)

            # Pressure-sensitive floor
            if "Alert!" in output:

                print("  Pressure-sensitive floor detected!")

                pressure_direction = direction

                # The droid is automatically returned
                # to the Security Checkpoint.
                continue

            next_room = parse_room(output)

            next_name = next_room["name"]

            if not next_name:
                print("  Could not identify destination.")
                print(output)

                command(droid, DIRECTIONS[direction])
                continue

            # Record connections
            connections.setdefault(room_name, {})[
                direction
            ] = next_name

            connections.setdefault(next_name, {})[
                DIRECTIONS[direction]
            ] = room_name

            print(f"  Found room: {next_name}")

            # Explore new rooms recursively
            if next_name not in visited:

                explore_room(next_room, output)

            # Return to the previous room
            command(droid, DIRECTIONS[direction])

    print("\n" + "=" * 50)
    print("STARTING SHIP EXPLORATION")
    print("=" * 50)

    initial_output = droid.get_output()
    initial_room = parse_room(initial_output)

    if not initial_room["name"]:
        raise RuntimeError(
            "Could not identify starting room:\n" + initial_output
        )

    start = initial_room["name"]

    explore_room(initial_room, initial_output)

    print("\n" + "=" * 50)
    print("EXPLORATION COMPLETED")
    print("=" * 50)

    print(f"Rooms discovered: {len(rooms)}")
    print(f"Items collected: {len(safe_items)}")

    for item in safe_items:
        print(f"  - {item}")

    print(f"\nSecurity checkpoint: {checkpoint}")
    print(f"Pressure direction: {pressure_direction}")

    return (
        rooms,
        connections,
        safe_items,
        start,
        checkpoint,
        pressure_direction
    )


# ============================================================
# PATHFINDING
# ============================================================

def find_path(connections, start, destination):

    queue = deque([(start, [])])
    visited = {start}

    while queue:

        current, path = queue.popleft()

        if current == destination:
            return path

        for direction, neighbor in connections.get(
            current, {}
        ).items():

            if neighbor not in visited:

                visited.add(neighbor)

                queue.append((
                    neighbor,
                    path + [direction]
                ))

    return None


def navigate(droid, path):

    for direction in path:
        print(f"  Moving {direction}")
        command(droid, direction)


# ============================================================
# SECURITY CHECKPOINT
# ============================================================

def solve_checkpoint(droid, items, pressure_direction):

    print("\n" + "=" * 50)
    print("SOLVING SECURITY CHECKPOINT")
    print("=" * 50)

    print(f"Available items: {len(items)}")
    print(f"Pressure direction: {pressure_direction}")

    if not pressure_direction:
        print("ERROR: Pressure-sensitive direction not found!")
        return None

    # Drop everything first
    print("\nDropping all items...")

    for item in items:
        command(droid, f"drop {item}")

    total_combinations = 2 ** len(items)

    print(f"Testing {total_combinations} combinations...\n")

    # Test every possible inventory combination
    for count in range(len(items) + 1):

        for combination in itertools.combinations(items, count):

            # Pick up selected items
            for item in combination:
                command(droid, f"take {item}")

            print(
                f"Testing {count}/{len(items)} items: "
                f"{list(combination)}"
            )

            # Attempt to pass the pressure-sensitive floor
            output = command(droid, pressure_direction)

            if "Alert!" not in output:

                print("\n" + "=" * 50)
                print("SUCCESS! CORRECT WEIGHT FOUND!")
                print("=" * 50)

                print(output)

                return output

            # Failed attempt: droid has been returned
            # to the checkpoint automatically.

            print("  Incorrect weight.")

            # Drop the tested combination
            for item in combination:
                command(droid, f"drop {item}")

    print("\nNo valid inventory combination found.")

    return None


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 50)
    print("ADVENT OF CODE 2019 - DAY 25")
    print("CRYOSTASIS")
    print("=" * 50)

    # Load Intcode program
    program = [
        int(x)
        for x in INPUT_FILE.read_text().strip().split(",")
    ]

    droid = Intcode(program)

    # Start droid
    droid.run()

    # Explore ship
    (
        rooms,
        connections,
        items,
        start,
        checkpoint,
        pressure_direction
    ) = explore(droid)

    if not checkpoint:
        print("\nERROR: Security Checkpoint not found!")
        return

    # Find route from starting room to checkpoint
    print("\n" + "=" * 50)
    print("NAVIGATING TO SECURITY CHECKPOINT")
    print("=" * 50)

    path = find_path(connections, start, checkpoint)

    if path is None:
        print("ERROR: Could not find route to checkpoint!")
        return

    print(f"Route: {path}")

    navigate(droid, path)

    # Test inventory combinations
    result = solve_checkpoint(
        droid,
        items,
        pressure_direction
    )

    if not result:
        return

    # Extract password
    numbers = re.findall(r"\d+", result)

    print("\n" + "=" * 50)
    print("ADVENT OF CODE DAY 25 - RESULT")
    print("=" * 50)

    if numbers:
        print(f"\nAIRLOCK PASSWORD: {numbers[-1]}")
    else:
        print("\nSuccess detected, but no numeric password found.")
        print("Inspect the output above.")

    print("\nCompleted!")


if __name__ == "__main__":
    main()
