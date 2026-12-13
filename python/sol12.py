from collections import OrderedDict, deque
from pathlib import Path

from tqdm import tqdm

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
type Coo = tuple[int, int]
SIZE = None


def classify_room(room: Room) -> set[tuple[str, str]]:
    """Return the connected pairs of side doors.

    Returns:
        The set of connected side-door pairs. An empty set means dead; six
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

    reachable_from: dict[str, set[Coo]] = {}
    for side, (start_row, start_col) in doors.items():
        visited = {(start_row, start_col)}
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
                    and (next_row, next_col) not in visited
                ):
                    visited.add((next_row, next_col))
                    pending.append((next_row, next_col))
        reachable_from[side] = visited

    connected_pairs = {
        (first, second)
        for index, first in enumerate(door_names)
        for second in door_names[index + 1 :]
        if doors[second] in reachable_from[first]
    }

    return connected_pairs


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


def count_rooms_after(room_name: str, starting_room: str, n: int, blueprints: BluePrints) -> int:
    """Count how many `room_name` rooms are in the room after recursively expanding `starting_room` `n` times."""
    counts = {}
    for rn in blueprints.keys():
        if rn not in counts:
            counts[rn] = 0
        else:
            counts[rn] += 1


def find_shortest_path(starting_room: str, blueprints: BluePrints, n: int) -> int:
    return None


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

    room_types: dict[str, str] = {}
    for name, r in blueprints.items():
        room_types[name] = classify_room(r[1])

    for name, type in room_types.items():
        print(f"{name}: {type}")

    # count = {".": 0, "#": 0, "good .": 0}
    # for i in tqdm(range(get_room_width(9))):
    #     prev_room, value = find_mundane_at((i, 0), "T", blueprints, 9)
    #     if prev_room != "9" and value == ".":
    #         count["good ."] += 1
    #     else:
    #         count[value] += 1

    # for i in range(125):
    #     print(find_room_at((0, i), "T", blueprints, 2)[1], end=" ", flush=True)

    # print(find_mundane_at((6131066257800, 6131066257800), "T", blueprints, 9))


print(algorithm())
