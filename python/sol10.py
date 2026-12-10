from pathlib import Path


def get_relevant_neighbors(region: list[list[str]], lengths: dict[tuple[int, int], int], pos: tuple[int, int]) -> list[tuple[int, int]]:
    """Return neighbors without length and the shelter pos."""
    dirs = {
        "top": (pos[0] - 1, pos[1]),
        "down": (pos[0] + 1, pos[1]),
        "left": (pos[0], pos[1] - 1),
        "right": (pos[0], pos[1] + 1),
    }
    neighbors = []

    for d in dirs.values():
        if region[d[0]][d[1]] in [".", "S"] and d not in lengths:
            neighbors.append(d)

    return neighbors


def calculate_shortest_path_length(region: list[list[str]], robots_pos: list[tuple[int, int]]) -> dict[tuple[int, int], int]:
    lengths: dict[tuple[int, int], int] = {r: 0 for r in robots_pos}

    # Move to the next cell(s) (queue, BFS)
    queues: list[tuple[int, list[tuple[int, int]]]] = []
    for r in robots_pos:
        queues.append((1, [r]))

    finished = False
    while not finished:
        for i, q in enumerate(queues.copy()):
            l = q[0]
            queue = q[1]
            new_queue = []
            for pos in queue:
                neighbors = get_relevant_neighbors(region, lengths, pos)
                for n in neighbors:
                    lengths[n] = l
                    new_queue.append(n)
            l += 1
            queues[i] = (l, new_queue.copy())

        finished = True
        for q in queues:
            if len(q[1]) > 0:
                finished = False
                break

    return lengths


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


def algorithm():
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

    mult = 1
    for i, r in enumerate(regions):
        sum = 0
        rpos = find_robots_pos(r)
        lengths = calculate_shortest_path_length(r, rpos)
        spos = find_shelters_pos(r)
        for s in spos:
            sum += lengths[s]
        mult *= sum

    return mult


print(algorithm())
