from collections import Counter
from pathlib import Path
from time import perf_counter

ORDER = ["r", "o", "y", "g", "b", "v"]


def jump_length(current: str, new: str) -> str:
    """Calculates the jump length from the current color to the new color."""
    current_index = ORDER.index(current)
    if current == new:
        return len(ORDER)
    if new in ORDER[current_index + 1 :]:
        return ORDER.index(new) - current_index
    return len(ORDER) - current_index + ORDER.index(new)


def rearrange_program(program: list[str]) -> list[str]:
    count: Counter[str] = Counter()
    for c in ORDER:
        count[c] = program.count(c)
    rearranged = []
    # Put reds in front
    rearranged.extend(["r"] * count["r"])
    # Put the remaining colors in reverse order
    for c in ORDER[-1:0:-1]:
        rearranged.extend([c] * count[c])
    return rearranged


def algorithm(rearrange: bool) -> int:
    """Algorithm for day 2 aoc problem (https://adventofcode.com/2026/day/2)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p2.txt"
    with input_path.open(encoding="utf-8") as input_file:
        program = list(input_file.read())

    if rearrange:
        program = rearrange_program(program)

    result = 0
    current = "r"
    for p in program:
        result += jump_length(current, p)
        current = p

    return result


start_time = perf_counter()
result = algorithm(True)
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
