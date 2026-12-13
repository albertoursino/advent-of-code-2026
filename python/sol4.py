from math import ceil
from pathlib import Path
from time import perf_counter

COLORS = ["r", "o", "y", "g", "b", "v"]


def count_colors(s: str):
    count = 0
    for c in COLORS:
        if c in s:
            count += 1
    return count


def evaluate_sections(sections: list[str]) -> bool:
    """Examples with string "o??v???y":

    ```
    1.  2.   3.
    o?? o??v o??v?
    v?? ???y ??y??
    ?y?
    ```

    1. False because o != v
    2. False because v != y
    3. True because each "column" is valid
    """
    for i in range(len(sections[0])):
        elements = set()
        for j in range(len(sections)):
            e = sections[j][i]
            if e != "?":
                elements.add(e)
                if len(elements) > 1:
                    return False
    return True


def generate_instruction(row: str) -> int:
    if "?" not in row:
        for i in range(len(row)):
            pattern = row[: i + 1]
            times = int(len(row) / (i + 1)) + 1
            if (pattern * times)[: len(row)] == row:
                return i + 1
    elif row.count("?") == len(row) or count_colors(row) == 1:
        return 1
    else:
        num_colors = count_colors(row)
        for width in range(num_colors, len(row)):
            num_sections = ceil(len(row) / width)
            sections = [row[i * width : width * (i + 1)] for i in range(num_sections)]
            if len(sections[-1]) < width:
                # "B" stands for "Bonus": that char can be any color
                sections[-1] = sections[-1] + "?" * (width - len(sections[-1]))
            if evaluate_sections(sections):
                return width
    return len(row)


def algorithm() -> int:
    """Algorithm for problem 4 of AOC26 (https://adventofcode.com/2026/day/4)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p4.txt"
    barcode = ""
    with input_path.open(encoding="utf-8") as input_file:
        for row in input_file:
            barcode += row.strip("\n")

    return generate_instruction(barcode)


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
