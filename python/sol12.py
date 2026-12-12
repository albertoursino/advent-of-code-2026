from collections import OrderedDict
from pathlib import Path

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
type Coo = tuple[int, int]
SIZE = 5


def find_offset(x: int, n: int) -> int:
    room_size_after_expansions = pow(SIZE, n + 1)
    print(f"{room_size_after_expansions=}")
    width_interval = n * SIZE
    print(f"{width_interval=}")
    num_intervals = int(room_size_after_expansions / width_interval)
    print(f"{num_intervals=}")
    for i in range(num_intervals):
        l = i * width_interval
        r = i * width_interval + width_interval - 1
        if x >= l and x <= r:
            return abs(x - l)


def remove_offset(coo: Coo, n: int) -> Coo:
    pass


def find_room_at(coo: Coo, room: Room, n: int) -> str:
    """Return room name at `(x, y)` after expanding `room` `n` times."""
    x, y = coo

    room_size_after_expansions = pow(SIZE, n + 1)

    if x > room_size_after_expansions or y > room_size_after_expansions:
        raise ValueError(f"Coordinates {(x, y)} are out of the room with dimensions {room_size_after_expansions}.")

    # Backward
    steps: OrderedDict[int, Coo] = OrderedDict()  # {num_expansions, coo_creator_room}
    xi, yi = x, y
    while n > 0:
        kxi = find_offset(xi, n)
        kyi = find_offset(yi, n)
        print(f"({xi},{yi}) -> offset dx: {kxi}, dy: {kyi}")
        xi = int((xi - kxi) / SIZE)
        yi = int((yi - kyi) / SIZE)
        steps[n - 1] = (xi, yi)
        n -= 1

    # Forward
    initial_room = room[steps[0][0]][steps[0][1]]
    for n, r in reversed(steps.items()):
        room = room

    return steps


def find_shortest_path(rooms: list[Room]) -> int:
    return None


def algorithm():
    """Algorithm for problem 12 of AOC26 (https://adventofcode.com/2026/day/12)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p12.txt"

    rooms: BluePrints = {}  # {"T": [recursive_template, mundane_template]}
    with input_path.open(encoding="utf-8") as input_file:
        line = input_file.read().split("\n")

    for l in line:
        if "Room" in l:
            room_name = l.split(" ")[1][1:2]
        elif l == "":
            continue
        elif "#" not in l:
            if not room_name in rooms:
                rooms[room_name] = [[list(l)], []]
            else:
                rooms[room_name][0].append(list(l))
        elif "#" in l:
            rooms[room_name][1].append(list(l))

    print(find_room_at((24, 24), rooms["T"][0], 1))

    # return find_shortest_path(rooms)


print(algorithm())
