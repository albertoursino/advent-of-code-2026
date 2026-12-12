from collections import OrderedDict
from pathlib import Path

from tqdm import tqdm

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
type Coo = tuple[int, int]
SIZE = None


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

    # count = {".": 0, "#": 0, "good .": 0}
    # for i in tqdm(range(get_room_width(9))):
    #     prev_room, value = find_mundane_at((i, 0), "T", blueprints, 9)
    #     if prev_room != "9" and value == ".":
    #         count["good ."] += 1
    #     else:
    #         count[value] += 1

    # for i in range(125):
    #     print(find_room_at((0, i), "T", blueprints, 2)[1], end=" ", flush=True)

    # print(find_room_at((12, 0), "T", blueprints, 1))


print(algorithm())
