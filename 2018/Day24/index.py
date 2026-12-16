
from pathlib import Path
import re
from copy import deepcopy


INPUT_FILE = Path("2018/Day24/input.txt")


def parse_input():
    armies = {0: [], 1: []}
    current_army = None

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            if line == "Immune System:":
                current_army = 0
                continue

            if line == "Infection:":
                current_army = 1
                continue

            pattern = (
                r"(\d+) units each with (\d+) hit points "
                r"(?:\((.*?)\) )?with an attack that does "
                r"(\d+) (\w+) damage at initiative (\d+)"
            )

            match = re.match(pattern, line)

            if not match:
                raise ValueError(f"Could not parse line: {line}")

            units, hp, traits, damage, attack_type, initiative = match.groups()

            weaknesses = set()
            immunities = set()

            if traits:
                for trait in traits.split("; "):
                    if trait.startswith("weak to "):
                        weaknesses.update(
                            trait[8:].split(", ")
                        )
                    elif trait.startswith("immune to "):
                        immunities.update(
                            trait[10:].split(", ")
                        )

            armies[current_army].append({
                "army": current_army,
                "id": len(armies[current_army]) + 1,
                "units": int(units),
                "hp": int(hp),
                "damage": int(damage),
                "attack_type": attack_type,
                "initiative": int(initiative),
                "weaknesses": weaknesses,
                "immunities": immunities,
            })

    return armies


def effective_power(group):
    return group["units"] * group["damage"]


def calculate_damage(attacker, defender):
    if attacker["attack_type"] in defender["immunities"]:
        return 0

    damage = effective_power(attacker)

    if attacker["attack_type"] in defender["weaknesses"]:
        damage *= 2

    return damage


def simulate(original_armies, boost=0):
    armies = deepcopy(original_armies)

    for group in armies[0]:
        group["damage"] += boost

    while armies[0] and armies[1]:

        # Target selection.
        all_groups = armies[0] + armies[1]

        selection_order = sorted(
            all_groups,
            key=lambda g: (
                effective_power(g),
                g["initiative"]
            ),
            reverse=True
        )

        targets = {}
        selected_targets = set()

        for attacker in selection_order:
            enemy_army = 1 - attacker["army"]

            available_targets = [
                defender
                for defender in armies[enemy_army]
                if (enemy_army, defender["id"]) not in selected_targets
            ]

            if not available_targets:
                continue

            possible_targets = []

            for defender in available_targets:
                damage = calculate_damage(attacker, defender)

                if damage > 0:
                    possible_targets.append((
                        damage,
                        effective_power(defender),
                        defender["initiative"],
                        defender
                    ))

            if not possible_targets:
                continue

            possible_targets.sort(
                key=lambda x: (x[0], x[1], x[2]),
                reverse=True
            )

            target = possible_targets[0][3]

            targets[(attacker["army"], attacker["id"])] = target
            selected_targets.add((enemy_army, target["id"]))

        # Attacking phase.
        attack_order = sorted(
            all_groups,
            key=lambda g: g["initiative"],
            reverse=True
        )

        total_killed = 0

        for attacker in attack_order:
            if attacker["units"] <= 0:
                continue

            attacker_key = (attacker["army"], attacker["id"])

            if attacker_key not in targets:
                continue

            defender = targets[attacker_key]

            if defender["units"] <= 0:
                continue

            damage = calculate_damage(attacker, defender)

            killed = min(
                defender["units"],
                damage // defender["hp"]
            )

            defender["units"] -= killed
            total_killed += killed

        # Remove destroyed groups.
        armies[0] = [
            group for group in armies[0]
            if group["units"] > 0
        ]

        armies[1] = [
            group for group in armies[1]
            if group["units"] > 0
        ]

        # No units killed means combat cannot make progress.
        if total_killed == 0:
            return None, sum(
                group["units"]
                for army in armies.values()
                for group in army
            )

    if armies[0]:
        winner = 0
    elif armies[1]:
        winner = 1
    else:
        winner = None

    remaining_units = sum(
        group["units"]
        for army in armies.values()
        for group in army
    )

    return winner, remaining_units


def find_minimum_boost(armies):
    low = 0
    high = 1

    # Find an upper bound that produces an Immune System victory.
    while True:
        winner, _ = simulate(armies, high)

        if winner == 0:
            break

        high *= 2

    # Binary search for the smallest winning boost.
    while low < high:
        mid = (low + high) // 2

        winner, _ = simulate(armies, mid)

        if winner == 0:
            high = mid
        else:
            low = mid + 1

    return low


def main():
    armies = parse_input()

    print("Advent of Code 2018 - Day 24")
    print("--------------------------------")

    # Part 1.
    winner, remaining = simulate(armies)

    print("Part 1:")
    print(f"Winning army: {'Immune System' if winner == 0 else 'Infection'}")
    print(f"Remaining units: {remaining}")
    print()

    # Part 2.
    boost = find_minimum_boost(armies)

    winner, remaining = simulate(armies, boost)

    print("Part 2:")
    print(f"Minimum boost: {boost}")
    print(f"Winning army: {'Immune System' if winner == 0 else 'Infection'}")
    print(f"Remaining units: {remaining}")
    print("--------------------------------")


if __name__ == "__main__":
    main()
