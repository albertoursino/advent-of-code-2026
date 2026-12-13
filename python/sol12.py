from collections import OrderedDict, deque
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
type Coo = tuple[int, int]
type RoomPaths = dict[str, tuple[tuple[Coo, Coo], int]]
type Quadrants = dict[str, RoomPaths]
SIZE = None


def classify_room(room: Room) -> dict[str, int]:
    """Return each connected side direction and its shortest path cost.

    Returns:
        A mapping from direction pairs (for example, ``"up - down"``) to the
        number of steps between their doors. An empty mapping means dead; six
        pairs mean fully traversable.

    Raises:
        ValueError: If the room is empty, ragged, contains invalid cells, or
            does not have a road at the center of each side.
    """
    if not room or not room[0]:
        raise ValueError("Room must be a non-empty grid.")

    height, width = len(room), len(room[0])
    if any(len(row) != width for row in room):
        raise ValueError("Room rows must have the same width.")
    if any(cell not in {"#", "."} for row in room for cell in row):
        raise ValueError("Room cells must be '#' walls or '.' roads.")

    door_names = ("left", "right", "up", "down")
    doors: dict[str, Coo] = {
        "left": (height // 2, 0),
        "right": (height // 2, width - 1),
        "up": (0, width // 2),
        "down": (height - 1, width // 2),
    }
    if len(set(doors.values())) != 4:
        raise ValueError("Room dimensions must provide four distinct side doors.")
    if any(room[row][col] != "." for row, col in doors.values()):
        raise ValueError("Each side must have a road door at its center.")

    distances_from: dict[str, dict[Coo, int]] = {}
    for side, (start_row, start_col) in doors.items():
        distances = {(start_row, start_col): 0}
        pending = deque([(start_row, start_col)])
        while pending:
            row, col = pending.popleft()
            for next_row, next_col in (
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ):
                if (
                    0 <= next_row < height
                    and 0 <= next_col < width
                    and room[next_row][next_col] == "."
                    and (next_row, next_col) not in distances
                ):
                    distances[next_row, next_col] = distances[row, col] + 1
                    pending.append((next_row, next_col))
        distances_from[side] = distances

    path_costs = {
        f"{first} - {second}": distances_from[first][doors[second]]
        for index, first in enumerate(door_names)
        for second in door_names[index + 1 :]
        if doors[second] in distances_from[first]
    }

    return path_costs


def get_room_width(n: int) -> int:
    return pow(SIZE, n + 1)


def find_mundane_at(coo: Coo, starting_room: str, blueprints: BluePrints, n: int) -> str:
    """Return room name at `(x, y)` after expanding recursively `room` `n - 1` times and mundanely the last time."""
    x, y = coo

    room_size_after_expansions = get_room_width(n)
    # print(room_size_after_expansions)

    if x >= room_size_after_expansions or y >= room_size_after_expansions:
        raise ValueError(f"Coordinates {(x, y)} are out of the room with dimensions {room_size_after_expansions}.")

    # Backward
    steps: OrderedDict[int, Coo] = OrderedDict()  # {num_expansions, coo_creator_room}
    xi, yi = x, y
    while n > 0:
        kxi = xi % SIZE
        kyi = yi % SIZE
        xi = int((xi - kxi) / SIZE)
        yi = int((yi - kyi) / SIZE)
        steps[n - 1] = (kxi, kyi)
        n -= 1
        if n == 0:
            first_room_coo = xi, yi

    # Forward
    prev_name = None
    for i, next_room_coo in enumerate(reversed(steps.values())):
        if i == 0:
            name = blueprints[starting_room][0][first_room_coo[0]][first_room_coo[1]]
        prev_name = name
        name = blueprints[name][0][next_room_coo[0]][next_room_coo[1]]
        value = blueprints[name][1][next_room_coo[0]][next_room_coo[1]]

    return prev_name, value


def find_all_paths(directions: dict[Coo, RoomPaths]) -> RoomPaths:
    """Find the shortest connected paths between the outer sides of a grid.

    Each grid cell supplies its connected side pairs, endpoint coordinates,
    and path costs. Moving between adjacent cells adds one step.
    """
    if not directions:
        return {}

    height = max(row for row, _ in directions) + 1
    width = max(col for _, col in directions) + 1
    if set(directions) != {(row, col) for row in range(height) for col in range(width)}:
        raise ValueError("Directions must contain every cell in a rectangular grid.")

    sides = ("left", "right", "up", "down")
    connections: dict[tuple[Coo, str], list[tuple[tuple[Coo, str], int]]] = {}
    endpoint_coordinates: dict[tuple[Coo, str], Coo] = {}

    for cell, room_paths in directions.items():
        for direction, (coordinates, cost) in room_paths.items():
            path_sides = tuple(side.strip() for side in direction.split("-"))
            if len(path_sides) != 2 or any(side not in sides for side in path_sides):
                raise ValueError(f"Invalid room direction pair: {direction!r}.")
            if path_sides[0] == path_sides[1] or cost < 0:
                raise ValueError(f"Invalid path data for {direction!r}.")

            first_node = (cell, path_sides[0])
            second_node = (cell, path_sides[1])
            for node, coordinate in zip((first_node, second_node), coordinates):
                if node in endpoint_coordinates and endpoint_coordinates[node] != coordinate:
                    raise ValueError(f"Inconsistent coordinates for {node!r}.")
                endpoint_coordinates[node] = coordinate

            connections.setdefault(first_node, []).append((second_node, cost))
            connections.setdefault(second_node, []).append((first_node, cost))

    for row in range(height):
        for col in range(width):
            for side, neighbor, opposite in (
                ("right", (row, col + 1), "left"),
                ("down", (row + 1, col), "up"),
            ):
                first_node = ((row, col), side)
                second_node = (neighbor, opposite)
                if first_node in connections and second_node in connections:
                    connections[first_node].append((second_node, 1))
                    connections[second_node].append((first_node, 1))

    outer_doors = {
        "left": ((height // 2, 0), "left"),
        "right": ((height // 2, width - 1), "right"),
        "up": ((0, width // 2), "up"),
        "down": ((height - 1, width // 2), "down"),
    }
    paths: RoomPaths = {}
    for index, first in enumerate(sides):
        start = outer_doors[first]
        if start not in connections:
            continue

        costs = {start: 0}
        pending = [(0, start)]
        while pending:
            cost, node = heappop(pending)
            if cost != costs[node]:
                continue
            for neighbor, step_cost in connections[node]:
                next_cost = cost + step_cost
                if next_cost < costs.get(neighbor, float("inf")):
                    costs[neighbor] = next_cost
                    heappush(pending, (next_cost, neighbor))

        for second in sides[index + 1 :]:
            end = outer_doors[second]
            if end in costs:
                paths[f"{first} - {second}"] = (
                    (endpoint_coordinates[start], endpoint_coordinates[end]),
                    costs[end],
                )

    return paths


def build_next_quadrants(previous_quadrants: Quadrants, blueprints: BluePrints, n: int) -> Quadrants:
    """_summary_

    Args:
        previous_quadrants: {room_name: {"up - down": ((up coo, down coo), cost), ...}, ...}

    Returns:
        Next set of quadrants.
    """
    next_quads: Quadrants = {}
    for quad_to_update, possible_path in previous_quadrants.items():
        # Put previous quadrants together based on the order given by `room_name` (see original room)
        # and update coordinates with the new offsets
        original_room = blueprints[quad_to_update][0]
        directions: dict[Coo, RoomPaths] = {}
        for i in range(len(original_room)):
            for j in range(len(original_room)):
                prev_quad = previous_quadrants[original_room[i][j]]
                paths_for_ij: RoomPaths = {}
                for d, possible_path in prev_quad.items():
                    possible_path, cost = possible_path
                    if n == 1:
                        offset = 0
                    else:
                        offset = pow(SIZE, n)
                    paths_for_ij[d] = (
                        (
                            (possible_path[0][0] + offset + i, possible_path[0][1] + offset + j),
                            (possible_path[1][0] + offset + i, possible_path[1][1] + offset + j),
                        ),
                        cost,
                    )
                directions[(i, j)] = paths_for_ij

        # Find all possible paths side-to-side
        # Update the new quadrant `room_name` with the new paths, entry coordinates, and costs
        next_quads[quad_to_update] = find_all_paths(directions)

    return next_quads


def compute_initial_quadrants(blueprints: BluePrints) -> Quadrants:
    initial_quads: Quadrants = {}
    for name, rooms in blueprints.items():
        mundane = rooms[1]
        possible_directions = classify_room(mundane)
        for p in possible_directions:
            possible_directions[p] = (((0, 0), (0, 0)), possible_directions[p])
        initial_quads[name] = possible_directions
    return initial_quads


def algorithm():
    """Algorithm for problem 12 of AOC26 (https://adventofcode.com/2026/day/12)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p12.txt"

    blueprints: BluePrints = {}  # {"T": [recursive_template, mundane_template]}
    with input_path.open(encoding="utf-8") as input_file:
        line = input_file.read().split("\n")

    for l in line:
        if "Room" in l:
            room_name = l.split(" ")[1][1:2]
        elif l == "":
            continue
        elif "#" not in l:
            if not room_name in blueprints:
                blueprints[room_name] = [[list(l)], []]
            else:
                blueprints[room_name][0].append(list(l))
        elif "#" in l:
            blueprints[room_name][1].append(list(l))

    global SIZE

    SIZE = len(blueprints["T"][0])

    # print(SIZE)

    quads = compute_initial_quadrants(blueprints)
    for i in range(1, 10):
        quads = build_next_quadrants(quads, blueprints, i)

    print(quads["T"])


start_time = perf_counter()
algorithm()
print(f"Execution time: {perf_counter() - start_time:.3f} seconds")
