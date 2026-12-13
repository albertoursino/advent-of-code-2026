from collections import Counter
from math import sqrt
from pathlib import Path
from time import perf_counter
from typing import Literal

CONNECTIONS: dict[str, set[str]] = {}
COORDINATES: dict[str, set[str]] = {}


# --- PART 1 ---


def is_center(point: int, expected_jumps: int) -> bool:
    """Constraints:

    - jumps must be equal to `expected_jumps`
    - starting point must have 4 connections
    - next point where to jump must be a neighbor
    - we always jump on the same direction until the side of the square is reached
    - the side of the square has 3 connections
    """
    if len(CONNECTIONS[point]) < 4:
        return False
    neighbors = CONNECTIONS[point].copy()
    count = 0
    prev_point = point
    actual_point = neighbors.pop()
    jumps = 1
    while neighbors:
        if len(CONNECTIONS[actual_point]) == 3:  # reached the side
            if jumps != expected_jumps:
                return False
            count += 1
            if count == 3:
                return True
            actual_point = neighbors.pop()
            prev_point = point
            jumps = 1
            continue
        if jumps > expected_jumps:  # we started from a pivot point that is not in center
            return False

        temp = get_next_point(actual_point, prev_point)
        prev_point = actual_point
        actual_point = temp
        jumps += 1

    return False


# --- PART 2 ---


def find_path(p1: int, p2: int) -> list[int]:
    """Find points that go from p1 (included), pass from p2 and arrive at the edge (included).

    p1 and p2 must be on the same axis.
    """
    neighbors = CONNECTIONS[p1].copy()
    actual_point = neighbors.pop()
    prev_point = p1
    path = [p1, actual_point]
    found = False
    while True:
        if actual_point == p2:
            found = True
        next_point = get_next_point(actual_point, prev_point)
        if next_point is not None:
            path.append(next_point)
        if next_point is None or len(CONNECTIONS[next_point]) == len(CONNECTIONS[p1]) - 1:  # reached a side of the square
            if found:
                return path
            if len(neighbors) == 0:
                return None
            actual_point = neighbors.pop()
            prev_point = p1
            path = [p1, actual_point]
            continue
        temp = actual_point
        actual_point = next_point
        prev_point = temp


def get_points_on_axis(pivot_point: int) -> tuple[list[int], tuple[int]]:
    """Find points on the two axis that contain the pivot point p1.

    Pivot point: point with 4 neighbors.
    """
    neighbors = CONNECTIONS[pivot_point].copy()
    ax1 = None
    ax2 = None
    next_point = neighbors.pop()
    path = [pivot_point]
    while True:
        path.append(next_point)
        if len(CONNECTIONS[next_point]) == len(CONNECTIONS[pivot_point]) - 1:  # reached a side of the square
            if ax1 is None:
                ax1 = find_path(next_point, path[0])
                for e in ax1:
                    if e in neighbors:
                        neighbors.remove(e)
            else:
                ax2 = find_path(next_point, path[0])
                for e in ax2:
                    if e in neighbors:
                        neighbors.remove(e)
            if not neighbors:
                return ax1, ax2
            next_point = neighbors.pop()
            path = [pivot_point]
            continue
        next_point = get_next_point(next_point, path[-2])


def derive_coordinates(point: int, neighbors_with_coo: list[int]) -> tuple[int, int]:
    # print(f"Deriving coordinates of {point} given the common neigh with known coo {neighbors_with_coo}...")
    xs = []
    ys = []
    if len(neighbors_with_coo) == 2:
        opposite = CONNECTIONS[neighbors_with_coo[0]].intersection(CONNECTIONS[neighbors_with_coo[1]])
        opposite.remove(point)
        neighbors_with_coo.append(opposite.pop())
        for n in neighbors_with_coo:
            xs.append(COORDINATES[n][0])
            ys.append(COORDINATES[n][1])
        counts_xs = Counter(xs)
        counts_ys = Counter(ys)
        return (min(counts_xs, key=counts_xs.get), min(counts_ys, key=counts_ys.get))
    if len(neighbors_with_coo) == 3:
        for e in neighbors_with_coo:
            xs.append(COORDINATES[e][0])
            ys.append(COORDINATES[e][1])
        if len(set(xs)) == len(xs):
            counts = Counter(ys)
            return (int(sum(xs) / 3), max(counts, key=counts.get))
        if len(set(ys)) == len(ys):
            counts = Counter(xs)
            return (max(counts, key=counts.get), int(sum(ys) / 3))


def generate_coordinates() -> dict[tuple[int, int]]:
    COORDINATES[1] = (47, 30)
    COORDINATES[2] = (29, 59)
    COORDINATES[3] = (56, 35)

    x1, y1 = get_points_on_axis(1)
    x2, y2 = get_points_on_axis(2)
    x3, y3 = get_points_on_axis(3)

    # Inject coordinates in the first main lines
    for e in x1:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[1][0] - x1.index(e) + x1.index(1), COORDINATES[1][1])
    for e in y1:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[1][0], COORDINATES[1][1] - y1.index(e) + y1.index(1))
    for e in x2:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[2][0], COORDINATES[2][1] - x2.index(e) + x2.index(2))
    for e in y2:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[2][0] + y2.index(e) - y2.index(2), COORDINATES[2][1])
    for e in x3:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[3][0], COORDINATES[3][1] - x3.index(e) + x3.index(3))
    for e in y3:
        if e not in COORDINATES:
            COORDINATES[e] = (COORDINATES[3][0] + y3.index(e) - y3.index(3), COORDINATES[3][1])

    missing_coordinates = set(CONNECTIONS.keys()).difference(set(COORDINATES.keys()))
    while missing_coordinates:
        e = missing_coordinates.pop()
        neighbors = CONNECTIONS[e]
        common_neighbors = set(COORDINATES.keys()).intersection(neighbors)
        # print(f"Missing coordinate for: {e}")
        if len(common_neighbors) > 1:
            try:
                COORDINATES[e] = derive_coordinates(e, list(common_neighbors))
            except KeyError:
                missing_coordinates.add(e)
        else:
            missing_coordinates.add(e)

    return COORDINATES


# --- SHARED ---


def get_next_point(point: int, prev_point: int) -> int:
    """Get point after `point` -> `prev_point` (on the same axis)."""
    neighbors = CONNECTIONS[point].copy()
    neighbors.remove(prev_point)
    for n in neighbors:
        next_point_neighbors = CONNECTIONS[n].copy()
        next_point_neighbors.remove(point)
        if len(next_point_neighbors.intersection(CONNECTIONS[prev_point])) == 0:
            return n


def create_connections(instructions: list[str]) -> dict[int, set[int]]:
    connections: dict[int, set[int]] = {}
    for i in instructions:
        main = int(i[: i.index("-")])
        others = {int(x) for x in i[i.index("-") + 1 :].split(",")}
        if main not in connections:
            connections[main] = others
        else:
            connections[main] = connections[main].union(others)
        for o in others:
            if o in connections:
                connections[o].add(main)
            else:
                connections[o] = {main}
    return connections


def algorithm(part: Literal[1, 2]) -> int:
    """Algorithm for problem 6 of AOC26 (https://adventofcode.com/2026/day/6)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p6.txt"
    with input_path.open(encoding="utf-8") as input_file:
        instructions = input_file.read().split("\n")

    global CONNECTIONS
    CONNECTIONS = create_connections(instructions)

    if part == 1:
        expected_jumps = int(sqrt(len(CONNECTIONS)) / 2)
        for key in CONNECTIONS:
            if is_center(key, expected_jumps):
                return key
    if part == 2:
        global COORDINATES
        COORDINATES = generate_coordinates()
        return COORDINATES[2026]


start_time = perf_counter()
result = algorithm(2)
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
