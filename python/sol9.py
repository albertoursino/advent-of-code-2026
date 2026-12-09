from pathlib import Path


GRID: dict[tuple[int, int], str] = {}
HEIGHT = None
WIDTH = None
DIRECTIONS = ["|", "-", "F", "L", "7", "J"]


def evaluate_neighbors(coo: tuple[int, int]) -> set[str] | str:
    if not isinstance(GRID[coo], tuple) and not GRID[coo] == ".":
        raise ValueError

    x = coo[0]
    y = coo[1]

    if x == 0 and y == 0:  # I'm top left
        print(f"{coo} -> top left")
    elif x == 0 and y == WIDTH - 1:  # I'm top right
        print(f"{coo} -> top right")
    elif x == HEIGHT - 1 and y == 0:  # I'm bottom left
        print(f"{coo} -> bottom left")
    elif x == HEIGHT - 1 and y == WIDTH - 1:  # I'm bottom right
        print(f"{coo} -> bottom right")


def update_grid():
    """For each tuple in the grid:

    - If there's already a letter leave it
    - If there's a dot (.), evaluate neighbors and create a set with all possible configs
    - If there's a set (e.g., {F, L}), evaluate neighbors and update the set
    """
    for t, v in GRID.items():
        if isinstance(v, tuple) or v == ".":
            GRID[t] = evaluate_neighbors(t)


def algorithm():
    """Algorithm for problem 9 of AOC26 (https://adventofcode.com/2026/day/9)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p9.txt"

    global HEIGHT, WIDTH

    with input_path.open(encoding="utf-8") as input_file:
        input = input_file.read().split("\n")
        HEIGHT = len(input)
        WIDTH = len(input[0])
        for i, row in enumerate(input):
            for j, e in enumerate(row):
                GRID[(i, j)] = e

    print(update_grid())


print(algorithm())
