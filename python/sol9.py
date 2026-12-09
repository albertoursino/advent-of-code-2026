from pathlib import Path

import tqdm

HEIGHT = None
WIDTH = None
DIRECTIONS = ["|", "-", "F", "L", "7", "J"]
HT = 0


def get_next_node(actual_coo: tuple[int, int], prev_coo: tuple[int, int], grid: dict[tuple[int, int], set[str]]) -> tuple[int, int]:
    """Return the pipe neighbor other than the cell just visited.

    Args:
        actual_coo: Coordinate of the current pipe.
        prev_coo: Coordinate of the previous cell in the path.

    Returns:
        The coordinate of the pipe's other connected neighbor.

    Raises:
        ValueError: If the current cell is missing, unresolved, or not connected
            to the previous cell.
    """
    possibilities = grid.get(actual_coo)
    if possibilities is None or len(possibilities) != 1:
        raise ValueError(f"{actual_coo} must have exactly one pipe. There's no loop here.")

    pipe = next(iter(possibilities))
    row, col = actual_coo
    connections = {
        "|": ((row - 1, col), (row + 1, col)),
        "-": ((row, col - 1), (row, col + 1)),
        "F": ((row + 1, col), (row, col + 1)),
        "L": ((row - 1, col), (row, col + 1)),
        "7": ((row + 1, col), (row, col - 1)),
        "J": ((row - 1, col), (row, col - 1)),
    }

    if pipe not in connections:
        raise ValueError(f"{actual_coo} contains a non-pipe tile: {pipe}")

    first, second = connections[pipe]
    if prev_coo == first:
        return second
    if prev_coo == second:
        return first
    raise ValueError(f"{prev_coo} is not connected to {actual_coo} ({pipe})")


def get_loop_length(coo: tuple[int, int], grid: dict[tuple[int, int], set[str]]) -> int | None:
    """Returns length of the loop (if any) starting from `coo`."""

    actual_coo = coo

    possible_pipes = grid[actual_coo]
    if len(possible_pipes) != 1:
        raise ValueError(f"{actual_coo} must have one pipe: {possible_pipes}")
    actual = next(iter(possible_pipes))

    if actual == "|":  # go up as first move
        next_coo = (actual_coo[0] - 1, actual_coo[1])
    elif actual == "-":  # go left
        next_coo = (actual_coo[0], actual_coo[1] - 1)
    elif actual == "F":  # go down
        next_coo = (actual_coo[0] + 1, actual_coo[1])
    elif actual == "L":  # go up
        next_coo = (actual_coo[0] - 1, actual_coo[1])
    elif actual == "7":  # go down
        next_coo = (actual_coo[0] + 1, actual_coo[1])
    elif actual == "J":  # go up
        next_coo = (actual_coo[0] - 1, actual_coo[1])
    else:
        return None

    if next_coo not in grid or len(grid[next_coo]) != 1 or grid[next_coo] == {"#"}:
        return None

    l = 1
    visited = {coo}
    while True:
        # print(f"{actual_coo} -> {next_coo}")
        if next_coo == coo:
            return l
        if next_coo in visited:
            return None
        visited.add(next_coo)
        try:
            temp = get_next_node(next_coo, actual_coo, grid)
        except ValueError:
            return None
        actual_coo = next_coo
        next_coo = temp
        l += 1


def check_loop_length(l: int, grid: dict[tuple[int, int], set[str]]):
    # print(f"l: {l} == {len(grid) - ht}?")
    return l == len(grid) - HT


def evaluate_neighbors(coo: tuple[int, int], grid: dict[tuple[int, int], set[str]]) -> None:
    """Prune pipe possibilities for `coo` in place using its neighbors."""
    x = coo[0]
    y = coo[1]

    if x == 0 and y == 0:  # I'm top left
        grid[coo] = {"F"}
        return
    elif x == 0 and y == WIDTH - 1:  # I'm top right
        grid[coo] = {"7"}
        return
    elif x == HEIGHT - 1 and y == 0:  # I'm bottom left
        grid[coo] = {"L"}
        return
    elif x == HEIGHT - 1 and y == WIDTH - 1:  # I'm bottom right
        grid[coo] = {"J"}
        return

    top = (x - 1, y)
    down = (x + 1, y)
    left = (x, y - 1)
    right = (x, y + 1)

    if y == 0:  # I'm on the left edge
        left = None
    elif y == WIDTH - 1:  # I'm on the right edge
        right = None
    elif x == 0:  # I'm on the top edge
        top = None
    elif x == HEIGHT - 1:  # I'm on the bottom edge
        down = None

    if grid[coo] == {"."}:
        grid[coo] = set(DIRECTIONS)

    for d in grid[coo].copy():
        if d == "|":
            if (
                top
                and down
                and not grid[top].isdisjoint({".", "|", "F", "7"})
                and not grid[down].isdisjoint({".", "|", "L", "J"})
                and (not left or not grid[left].isdisjoint({".", "|", "7", "J", "#"}))
                and (not right or not grid[right].isdisjoint({".", "|", "F", "L", "#"}))
            ):
                continue
        elif d == "-":
            if (
                (not top or not grid[top].isdisjoint({".", "-", "L", "J", "#"}))
                and (not down or not grid[down].isdisjoint({".", "-", "F", "7", "#"}))
                and left
                and right
                and not grid[left].isdisjoint({".", "-", "L", "F"})
                and not grid[right].isdisjoint({".", "-", "7", "J"})
            ):
                continue
        elif d == "F":
            if (
                (not top or not grid[top].isdisjoint({".", "-", "L", "J", "#"}))
                and down
                and not grid[down].isdisjoint({".", "|", "J", "L"})
                and (not left or not grid[left].isdisjoint({".", "|", "J", "7", "#"}))
                and right
                and not grid[right].isdisjoint({".", "-", "7", "J"})
            ):
                continue
        elif d == "L":
            if (
                top
                and not grid[top].isdisjoint({".", "|", "7", "F"})
                and (not down or not grid[down].isdisjoint({".", "-", "F", "7", "#"}))
                and (not left or not grid[left].isdisjoint({".", "|", "J", "7", "#"}))
                and right
                and not grid[right].isdisjoint({".", "-", "7", "J"})
            ):
                continue
        elif d == "7":
            if (
                (not top or not grid[top].isdisjoint({".", "-", "L", "J", "#"}))
                and down
                and not grid[down].isdisjoint({".", "|", "L", "J"})
                and left
                and not grid[left].isdisjoint({".", "-", "F", "L"})
                and (not right or not grid[right].isdisjoint({".", "|", "L", "F", "#"}))
            ):
                continue
        elif d == "J" and (
            top
            and not grid[top].isdisjoint({".", "|", "7", "F"})
            and (not down or not grid[down].isdisjoint({".", "-", "F", "7", "#"}))
            and left
            and not grid[left].isdisjoint({".", "-", "F", "L"})
            and (not right or not grid[right].isdisjoint({".", "|", "L", "F", "#"}))
        ):
            continue

        grid[coo].remove(d)

    if len(grid[coo]) == 0:
        raise ValueError(f"There are not valid directions for {coo}")


def update_grid(grid: dict[tuple[int, int], set[str]]) -> dict[tuple[int, int], set[str]]:
    """For each tuple in the grid:

    - If there's already a letter leave it
    - If there's a dot (.), evaluate neighbors and create a set with all possible configs
    - If there's a set (e.g., {F, L}), evaluate neighbors and update the set
    """
    for t, v in grid.items():
        if len(v) > 1 or "." in v:
            evaluate_neighbors(t, grid)
    return grid


def update_till_stable(grid: dict[tuple[int, int], set[str]]) -> dict[tuple[int, int], set[str]]:
    dots = count_dots(grid)
    while True:
        grid = update_grid(grid)
        updated_dots = count_dots(grid)
        if updated_dots == dots:
            break
        dots = updated_dots
    return grid


def write_grid(grid: dict[tuple[int, int], set[str]]) -> None:
    """Write the grid to `path`, showing ambiguous cells as dots."""
    rows = []
    for x in range(HEIGHT):
        row = []
        for y in range(WIDTH):
            possibilities = grid[(x, y)]
            if not possibilities:
                raise ValueError(f"Grid cell {(x, y)} has no possible values")
            row.append("." if len(possibilities) > 1 else next(iter(possibilities)))
        rows.append("".join(row))

    Path("p9-debug.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def remove_bad_guess(
    grid: dict[tuple[int, int], set[str]],
    coo: tuple[int, int],
    guess: str,
) -> None:
    """Remove a rejected candidate and fail if none remain for the cell."""
    possibilities = grid[coo]
    possibilities.remove(guess)
    if not possibilities:
        raise ValueError(f"No possible values remain for grid cell {coo}")


def count_dots(grid: dict[tuple[int, int], set[str]]) -> int:
    """Count cells that `write_grid` displays as dots.

    Args:
        grid: Grid mapping coordinates to their possible pipe values.

    Returns:
        The number of ambiguous cells and literal dot cells.
    """
    return sum(1 for possibilities in grid.values() if len(possibilities) > 1 or "." in possibilities)


def find_print_time(grid: dict[tuple[int, int], set[str]]) -> int:
    times = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

    sum = 0

    for k, v in grid.items():
        value = v.copy()
        x = k[0]
        y = k[1]
        if len(value) == 1:
            value = value.pop()
            if value != "#":
                sum += times[value] * (1 + x + y * 1000)

    return sum


def algorithm():
    """Algorithm for problem 9 of AOC26 (https://adventofcode.com/2026/day/9)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p9.txt"

    global HEIGHT, WIDTH, HT

    grid: dict[tuple[int, int], set[str]] = {}

    with input_path.open(encoding="utf-8") as input_file:
        inp = input_file.read().split("\n")
        HEIGHT = len(inp)
        WIDTH = len(inp[0])
        for i, row in enumerate(inp):
            for j, e in enumerate(row):
                grid[(i, j)] = {e}

    for e in grid.values():
        if e == {"#"}:
            HT += 1

    grid = update_till_stable(grid)

    dots = count_dots(grid)
    with tqdm.tqdm(total=dots, desc="Resolving grid", unit="dot") as progress:
        while dots > 0:
            previous_dots = dots
            removed = False
            candidates = [(t, v) for t, v in grid.items() if len(v) == 2]

            for t, v in candidates:
                for possible_bad_guess in v.copy():
                    temp_grid = {coo: possibilities.copy() for coo, possibilities in grid.items()}

                    # print(f"Guessed {possible_bad_guess} from {v} (t: {t})")
                    temp_grid[t] = {possible_bad_guess}
                    try:
                        temp_grid = update_till_stable(temp_grid)
                    except Exception as e:
                        # print(f"Something bad happened. {possible_bad_guess} was a bad guess")
                        remove_bad_guess(grid, t, possible_bad_guess)
                        removed = True

                    if not removed:
                        try:
                            l = get_loop_length(t, temp_grid)  # only the last added char could have added a loop
                        except ValueError as e:
                            if "must have one pipe" in str(e):
                                continue
                        if l is not None and not check_loop_length(l, temp_grid):
                            # print(f"Small loop found. {possible_bad_guess} was a bad guess")
                            remove_bad_guess(grid, t, possible_bad_guess)
                            removed = True
                            break

                    if removed:  # the remaining candidate is the right one
                        break

                if removed:
                    break

            if removed:  # update grid with new information
                grid = update_till_stable(grid)
                try:
                    l = get_loop_length((0, 0), grid)
                    if l is not None:
                        check_loop_length(l, grid)
                        break
                except Exception as e:
                    print(f"Loop check not passed after removing: {e}")

            dots = count_dots(grid)
            progress.update(previous_dots - dots)

    return find_print_time(grid)


print(algorithm())
