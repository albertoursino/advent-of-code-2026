from __future__ import annotations

from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter
from typing import Literal


def get_relevant_neighbors(
    region: list[list[str]],
    pos: tuple[int, int],
    dists: dict[tuple[int, int], int],
) -> list[tuple[int, int]]:
    """Return neighbors still without a length."""
    dirs = {
        "top": (pos[0] - 1, pos[1]),
        "down": (pos[0] + 1, pos[1]),
        "left": (pos[0], pos[1] - 1),
        "right": (pos[0], pos[1] + 1),
    }
    neighbors = []

    for d in dirs.values():
        if region[d[0]][d[1]] in [".", "S", "@"] and d not in dists:
            neighbors.append(d)

    return neighbors


def calculate_distances(region: list[list[str]], shelters_pos: list[tuple[int, int]]) -> dict[tuple[int, int], int]:
    dists: dict[tuple[int, int], int] = {r: 0 for r in shelters_pos}

    # Move to the parent cell(s) (queue, BFS)
    queues: list[tuple[int, list[tuple[int, int]]]] = []
    for r in shelters_pos:
        queues.append((1, [r]))

    finished = False
    while not finished:
        for i, q in enumerate(queues.copy()):
            l = q[0]
            queue = q[1]
            new_queue = []
            for pos in queue:
                neighbors = get_relevant_neighbors(region, pos, dists)
                for n in neighbors:
                    dists[n] = l
                    new_queue.append(n)
            l += 1
            queues[i] = (l, new_queue.copy())

        finished = True
        for q in queues:
            if len(q[1]) > 0:
                finished = False
                break

    return dists


def find_robots_pos(region: list[list[str]]) -> list[tuple[int, int]]:
    robots_pos = []
    for i, row in enumerate(region):
        for j, e in enumerate(row):
            if e == "@":
                robots_pos.append((i, j))
    return robots_pos


def find_shelters_pos(region: list[list[str]]) -> list[tuple[int, int]]:
    shelters_pos = []
    for i, row in enumerate(region):
        for j, e in enumerate(row):
            if e == "S":
                shelters_pos.append((i, j))
    return shelters_pos


def calculate_estimated_cost(
    actual: RobotsPos,
    parent: RobotsPos | None,
    evaluated: dict[RobotsPos, tuple[int, RobotsPos | None]],
    dists: dict[tuple[int, int], int],
) -> int:
    """f(pos) = g(pos) + h(pos)"""
    if not parent:
        g = 0
    else:
        overall_dist = max(dists[p] for p in parent)
        g = evaluated[parent][0] - overall_dist + 1

    # We take the max dist to not overestimate at any step
    h = max(dists[p] for p in actual)

    return g + h


type RobotsPos = tuple[tuple[int, int], ...]
type Direction = Literal["top", "down", "left", "right"]


def get_new_pos(pos: tuple[int, int], dir: Direction, region: list[list[str]]) -> tuple[int, int]:
    """Move one cell in the given direction if the destination is traversable."""
    dirs = {
        "top": (pos[0] - 1, pos[1]),
        "down": (pos[0] + 1, pos[1]),
        "left": (pos[0], pos[1] - 1),
        "right": (pos[0], pos[1] + 1),
    }
    new_coo = dirs[dir]

    if region[new_coo[0]][new_coo[1]] in [".", "S", "@"]:
        return new_coo

    return pos


def get_next_combs(region: list[list[str]], robots_pos: RobotsPos) -> list[RobotsPos]:
    """Return the robot positions after each of the four possible moves."""
    combs: list[RobotsPos] = []
    directions: tuple[Direction, ...] = ("top", "down", "left", "right")
    for dir in directions:
        new_comb = []
        for pos in robots_pos:
            new_comb.append(get_new_pos(pos, dir, region))
        combs.append(tuple(new_comb))

    return combs


def run_a_star(region: list[list[str]]) -> int:
    """Return the minimum moves to shelter all robots, or raise if no path exists."""
    shelters_pos = find_shelters_pos(region)
    dists = calculate_distances(region, shelters_pos)

    robots_pos = tuple(find_robots_pos(region))
    start_f = max(dists[p] for p in robots_pos)

    open_set: list[tuple[int, tuple[RobotsPos, RobotsPos | None]]] = [(start_f, (robots_pos, None))]
    evaluated: dict[RobotsPos, tuple[int, RobotsPos | None]] = {robots_pos: (start_f, None)}

    goal_triplet: RobotsPos | None = None
    while open_set:
        f, (actual, _) = heappop(open_set)

        # Ignore duplicates with worse cost functions
        if evaluated[actual][0] != f:
            continue

        if all(region[coo[0]][coo[1]] == "S" for coo in actual):
            goal_triplet = actual
            break

        for c in get_next_combs(region, actual):
            if c == actual:
                continue
            cost = calculate_estimated_cost(c, actual, evaluated, dists)
            if c not in evaluated or evaluated[c][0] > cost:
                evaluated[c] = (cost, actual)  # there might be duplicates (we handle them above)
                heappush(open_set, (cost, (c, actual)))

    # Count moves of the optimal path
    moves = 0
    step = goal_triplet
    while step is not None and step != robots_pos:
        step = evaluated[step][1]
        moves += 1
    if step is None:
        raise ValueError("No path found from the initial positions to the shelters")

    return moves


def algorithm() -> int:
    """Algorithm for problem 10 of AOC26 (https://adventofcode.com/2026/day/10)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p10.txt"

    with input_path.open(encoding="utf-8") as input_file:
        rows = input_file.read().split("\n")

    regions: list[list[list[str]]] = []
    region: list[list[str]] = []
    for i, r in enumerate(rows):
        if r == "":
            regions.append(region)
            region = []
            continue
        elif i == len(rows) - 1:
            region.append(list(r))
            regions.append(region)
            break
        region.append(list(r))

    result = 1
    for parsed_region in regions:
        result *= run_a_star(parsed_region)

    return result


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
