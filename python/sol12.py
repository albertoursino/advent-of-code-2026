from collections import deque
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
type Coo = tuple[int, int]
type RoomBestPaths = dict[tuple[Coo, Coo], int]
type Quadrants = dict[str, RoomBestPaths]


def classify_room(room: Room) -> RoomBestPaths:
    """AI generated.

    Return the shortest cost between each connected pair of door coordinates.

    Returns:
        A mapping from door-coordinate pairs to their shortest path costs.
        An empty mapping means dead; six pairs mean fully traversable.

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

    path_costs: RoomBestPaths = {}
    for index, first in enumerate(door_names):
        for second in door_names[index + 1 :]:
            end = doors[second]
            if end in distances_from[first]:
                start = doors[first]
                first_coo, second_coo = sorted((start, end))
                path_costs[first_coo, second_coo] = distances_from[first][end]

    return path_costs


def find_all_paths(directions: dict[Coo, RoomBestPaths], child_size: int) -> RoomBestPaths:
    """AI generated.

    Find shortest paths between reachable pairs of boundary openings.

    Args:
        directions: Paths available inside each child quadrant.
        child_size: Side length of each child quadrant.

    Returns:
        Minimum costs keyed by pairs of opening coordinates in the new quadrant.
    """
    if not directions:
        return {}
    if child_size < 1:
        raise ValueError("Child quadrants must have positive size.")

    height = max(row for row, _ in directions) + 1
    width = max(col for _, col in directions) + 1
    if set(directions) != {(row, col) for row in range(height) for col in range(width)}:
        raise ValueError("Directions must contain every cell in a rectangular grid.")

    connections: dict[Coo, list[tuple[Coo, int]]] = {}
    side_ports: dict[Coo, dict[str, set[Coo]]] = {}
    for (row, col), room_paths in directions.items():
        origin = (row * child_size, col * child_size)
        side_ports[(row, col)] = {
            "left": set(),
            "right": set(),
            "up": set(),
            "down": set(),
        }
        for (start, end), cost in room_paths.items():
            if cost < 0:
                raise ValueError("Path costs cannot be negative.")
            translated_start = (origin[0] + start[0], origin[1] + start[1])
            translated_end = (origin[0] + end[0], origin[1] + end[1])
            connections.setdefault(translated_start, []).append((translated_end, cost))
            connections.setdefault(translated_end, []).append((translated_start, cost))

            for local_coo, translated_coo in (
                (start, translated_start),
                (end, translated_end),
            ):
                if local_coo[1] == 0:
                    side_ports[(row, col)]["left"].add(translated_coo)
                if local_coo[1] == child_size - 1:
                    side_ports[(row, col)]["right"].add(translated_coo)
                if local_coo[0] == 0:
                    side_ports[(row, col)]["up"].add(translated_coo)
                if local_coo[0] == child_size - 1:
                    side_ports[(row, col)]["down"].add(translated_coo)

    for row in range(height):
        for col in range(width):
            cell = (row, col)
            right_cell = (row, col + 1)
            for opening in side_ports[cell]["right"]:
                neighbor_opening = (opening[0], opening[1] + 1)
                if neighbor_opening in side_ports.get(right_cell, {}).get("left", set()):
                    connections.setdefault(opening, []).append((neighbor_opening, 1))
                    connections.setdefault(neighbor_opening, []).append((opening, 1))

            down_cell = (row + 1, col)
            for opening in side_ports[cell]["down"]:
                neighbor_opening = (opening[0] + 1, opening[1])
                if neighbor_opening in side_ports.get(down_cell, {}).get("up", set()):
                    connections.setdefault(opening, []).append((neighbor_opening, 1))
                    connections.setdefault(neighbor_opening, []).append((opening, 1))

    parent_height = height * child_size
    parent_width = width * child_size
    boundary_ports = sorted(
        {
            opening
            for ports in side_ports.values()
            for openings in ports.values()
            for opening in openings
            if opening[0] in {0, parent_height - 1} or opening[1] in {0, parent_width - 1}
        }
    )
    paths: RoomBestPaths = {}
    for index, start in enumerate(boundary_ports):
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

        for end in boundary_ports[index + 1 :]:
            if end in costs:
                paths[start, end] = costs[end]

    return paths


def build_next_quadrants(previous_quadrants: Quadrants, blueprints: BluePrints, n: int) -> Quadrants:
    """Generate next quadrants from the previous'.

    Args:
        previous_quadrants: Path costs keyed by endpoint-coordinate pairs.
        blueprints: Recursive room layouts used to arrange the previous quadrants.
        n: Expansion level, starting at one.

    Returns:
        Path costs for each expanded quadrant, keyed by endpoint coordinates.
    """
    next_quads: Quadrants = {}
    child_size = pow(len(blueprints["T"][0]), n)
    for quad_to_update in previous_quadrants:
        # Put previous quadrants together based on the order given by `room_name` (see original room)
        # Coordinates remain local; find_all_paths applies each cell's offset.
        original_room = blueprints[quad_to_update][0]
        quad_directions: dict[Coo, RoomBestPaths] = {}
        for i in range(len(original_room)):
            for j in range(len(original_room)):
                prev_quad = previous_quadrants[original_room[i][j]]
                quad_directions[(i, j)] = prev_quad

        # Find all possible paths side-to-side
        next_quads[quad_to_update] = find_all_paths(quad_directions, child_size)

    return next_quads


def compute_initial_quadrants(blueprints: BluePrints) -> Quadrants:
    initial_quads: Quadrants = {}
    for name, rooms in blueprints.items():
        mundane = rooms[1]
        initial_quads[name] = classify_room(mundane)
    return initial_quads


def algorithm() -> int | None:
    """Return the minimum left-to-right path cost, or None if no route exists."""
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

    size = len(blueprints["T"][0])
    quads = compute_initial_quadrants(blueprints)
    room_width = size
    for i in range(1, 10):
        quads = build_next_quadrants(quads, blueprints, i)
        room_width *= size

    left_to_right_costs = [
        cost
        for (start, end), cost in quads["T"].items()
        if (start[1] == 0 and end[1] == room_width - 1) or (end[1] == 0 and start[1] == room_width - 1)
    ]
    return min(left_to_right_costs, default=None)


start_time = perf_counter()
print(algorithm())
execution_time = perf_counter() - start_time
print(f"Execution time: {execution_time * 1000:.3f} ms")
