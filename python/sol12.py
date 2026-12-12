from pathlib import Path

from tqdm import tqdm

type BluePrints = dict[str, list[list[list[str]], list[list[str]]]]
type Room = list[list[str]]
SIZE = 5


def insert_room(room: Room, bigger_room: Room, starting_pos: tuple[int, int]) -> Room:
    for i in range(SIZE):
        for j in range(SIZE):
            new_y = starting_pos[0] + i
            new_x = starting_pos[1] + j
            bigger_room[new_y][new_x] = room[i][j]
    return bigger_room


def expand(room: Room, rooms: BluePrints) -> Room:
    s = len(room)
    expanded: Room = [[""] * (SIZE * s) for _ in range(SIZE * s)]
    for i, row in enumerate(room):
        for j, room_name in enumerate(row):
            copied_room = rooms[room_name]
            expanded = insert_room(copied_room[0], expanded, (i * SIZE, j * SIZE))
    return expanded


def deploy(room: Room, rooms: BluePrints) -> Room:
    return None


def find_shortest_path(room: Room) -> int:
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

    room_to_expand = rooms["T"][0]
    for _ in tqdm(range(8)):
        room_to_expand = expand(room_to_expand, rooms)

    workshop = deploy(room_to_expand, rooms)

    return find_shortest_path(workshop)


print(algorithm())
