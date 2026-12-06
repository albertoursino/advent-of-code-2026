from math import sqrt
from pathlib import Path


def create_connections(instructions: list[str]) -> dict[str, set[str]]:
    connections: dict[str, set[str]] = {}
    for i in instructions:
        main = i[: i.index("-")]
        others = set(i[i.index("-") + 1 :].split(","))
        if main not in connections:
            connections[main] = others
        else:
            # print(f"{main}: unifying {connections[main]} with {others}")
            connections[main] = connections[main].union(others)
        for o in others:
            if o in connections:
                connections[o].add(main)
            else:
                connections[o] = {main}
    return connections


def get_next_point(connections: dict[str, set[str]], point: str, prev_point: str) -> str:
    neighbors = connections[point].copy()
    neighbors.remove(prev_point)
    # print(f"Neighbors of {point} to evaluate: {neighbors}")
    for n in neighbors:
        next_point_neighbors = connections[n].copy()
        next_point_neighbors.remove(point)
        # print(f"{n}: checking sets {next_point_neighbors} and {connections[prev_point]}")
        # print(f"Difference: {next_point_neighbors.intersection(connections[prev_point])}")
        if len(next_point_neighbors.intersection(connections[prev_point])) == 0:
            return n


def is_center(connections: dict[str, set[str]], point: str, expected_jumps: int) -> bool:
    """Constraints:

    - jumps must be equal to `expected_jumps`
    - starting point must have 4 connections
    - next point where to jump must be a neighbor
    - we always jump on the same direction until the side of the square is reached
    - the side of the square has 3 connections
    """
    if len(connections[point]) < 4:
        return False

    neighbors = connections[point].copy()
    # print(f"Evaluating pivot {point} with neighbors: {neighbors}...")

    count = 0

    prev_point = point
    actual_point = neighbors.pop()
    jumps = 1
    while neighbors:
        # print(f"Moving to {actual_point}...")
        if len(connections[actual_point]) == 3:  # reached the side
            # print(f"Reached the side. Jumps: {jumps} (expected jumps = {expected_jumps}).")
            if jumps != expected_jumps:
                # print("Not a center")
                return False
            count += 1
            # print(f"Updated count: {count}")
            if count == 3:
                return True
            # print(f"Remaining neighbors to evaluate for {point}: {neighbors}")
            actual_point = neighbors.pop()
            prev_point = point
            jumps = 1
            continue
        if jumps > expected_jumps:  # we started from a pivot point that is not in center
            return False

        temp = get_next_point(connections, actual_point, prev_point)
        # print(f"Next point: {temp}")
        prev_point = actual_point
        actual_point = temp
        jumps += 1

    return False


def algorithm() -> int:
    """Algorithm for problem 6 of AOC26 (https://adventofcode.com/2026/day/6)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p6.txt"
    with input_path.open(encoding="utf-8") as input_file:
        instructions = input_file.read().split("\n")

    connections = create_connections(instructions)

    expected_jumps = int(sqrt(len(connections)) / 2)

    for key in connections:
        if is_center(connections, key, expected_jumps):
            return key


print(algorithm())
