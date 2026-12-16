
INPUT_FILE = "2024/Day24/input.txt"


def read_input():
    with open(INPUT_FILE, "r") as file:
        initial_data, gate_data = file.read().strip().split("\n\n")

    wires = {}

    for line in initial_data.splitlines():
        name, value = line.split(": ")
        wires[name] = int(value)

    gates = []

    for line in gate_data.splitlines():
        inputs, output = line.split(" -> ")
        a, operation, b = inputs.split()

        gates.append({
            "a": a,
            "op": operation,
            "b": b,
            "out": output
        })

    return wires, gates


def calculate_gate(a, operation, b):
    if operation == "AND":
        return a & b

    if operation == "OR":
        return a | b

    if operation == "XOR":
        return a ^ b

    raise ValueError(f"Unknown operation: {operation}")


# --------------------------------------------------
# PART 1
# --------------------------------------------------

def simulate(wires, gates):
    wires = wires.copy()
    pending = gates.copy()

    while pending:
        remaining = []
        progress = False

        for gate in pending:
            a = gate["a"]
            b = gate["b"]
            operation = gate["op"]
            output = gate["out"]

            if a in wires and b in wires:
                wires[output] = calculate_gate(
                    wires[a],
                    operation,
                    wires[b]
                )
                progress = True
            else:
                remaining.append(gate)

        if not progress:
            raise RuntimeError(
                "Unable to resolve remaining gates."
            )

        pending = remaining

    return wires


def get_output_number(wires):
    z_wires = sorted(
        [name for name in wires if name.startswith("z")],
        key=lambda name: int(name[1:]),
        reverse=True
    )

    binary = "".join(str(wires[name]) for name in z_wires)

    return int(binary, 2), binary


def solve_part1(initial_wires, gates):
    wires = simulate(initial_wires, gates)

    result, binary = get_output_number(wires)

    print(f"Binary output: {binary}")
    print(f"Decimal output: {result}")

    return result


# --------------------------------------------------
# PART 2
# --------------------------------------------------

def solve_part2(gates):
    # Find all gate output names
    outputs = {gate["out"] for gate in gates}

    # Map each input wire to the gates using it
    consumers = {}

    for gate in gates:
        consumers.setdefault(gate["a"], []).append(gate)
        consumers.setdefault(gate["b"], []).append(gate)

    # Find the highest z output (final carry bit)
    z_outputs = [
        name for name in outputs
        if name.startswith("z")
    ]

    highest_z = max(
        z_outputs,
        key=lambda name: int(name[1:])
    )

    suspicious = set()
    reasons = {}

    def flag(wire, reason):
        suspicious.add(wire)
        reasons.setdefault(wire, []).append(reason)

    for gate in gates:
        a = gate["a"]
        b = gate["b"]
        op = gate["op"]
        out = gate["out"]

        input_wires = {a, b}

        # Check 1:
        # Every z output except the final carry
        # must be produced by an XOR gate.
        if out.startswith("z") and out != highest_z:
            if op != "XOR":
                flag(out, "z output is not XOR")

        # Check 2:
        # XOR gates with non-x/y inputs should
        # normally produce a z output.
        if op == "XOR":
            is_xy_gate = (
                a.startswith("x") or a.startswith("y")
            ) and (
                b.startswith("x") or b.startswith("y")
            )

            if not is_xy_gate and not out.startswith("z"):
                flag(out, "internal XOR does not produce z")

        # Check 3:
        # AND gates other than the initial carry
        # should feed an OR gate.
        if op == "AND":
            is_first_bit = input_wires == {"x00", "y00"}

            if not is_first_bit:
                used_by_or = any(
                    consumer["op"] == "OR"
                    for consumer in consumers.get(out, [])
                )

                if not used_by_or:
                    flag(out, "AND output does not feed OR")

        # Check 4:
        # OR gates (except the final carry output)
        # should feed an XOR gate.
        if op == "OR" and out != highest_z:
            used_by_xor = any(
                consumer["op"] == "XOR"
                for consumer in consumers.get(out, [])
            )

            if not used_by_xor:
                flag(out, "OR output does not feed XOR")

        # Check 5:
        # Intermediate XOR gates for x/y bits,
        # except bit zero, should feed both an XOR
        # and an AND gate.
        if op == "XOR":
            is_xy_gate = (
                (a.startswith("x") and b.startswith("y")) or
                (a.startswith("y") and b.startswith("x"))
            )

            if is_xy_gate and a not in ("x00", "y00") and b not in ("x00", "y00"):
                used_by = {
                    consumer["op"]
                    for consumer in consumers.get(out, [])
                }

                if not {"XOR", "AND"}.issubset(used_by):
                    flag(out, "propagate XOR does not feed XOR and AND")

    print("\nSuspicious output wires:")
    for wire in sorted(suspicious):
        print(f"{wire}: {', '.join(reasons[wire])}")

    answer = ",".join(sorted(suspicious))

    print("\nPart 2 answer:")
    print(answer)

    if len(suspicious) != 8:
        print(
            f"\nWARNING: Expected 8 wires involved in swaps, "
            f"but found {len(suspicious)}."
        )
        print(
            "Inspect the suspicious gates and adjust the "
            "structural checks if necessary."
        )

    return answer


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    initial_wires, gates = read_input()

    print("=" * 50)
    print("PART 1")
    print("=" * 50)

    part1 = solve_part1(initial_wires, gates)

    print("\n" + "=" * 50)
    print("PART 2")
    print("=" * 50)

    part2 = solve_part2(gates)

    print("\n" + "=" * 50)
    print("FINAL RESULTS")
    print("=" * 50)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
