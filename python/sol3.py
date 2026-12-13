from pathlib import Path
from time import perf_counter


def is_square(matrix: list[list[str]], top_left_vertex: tuple[int, int], top_right_vertex: tuple[int, int]) -> bool:
    """Check if a normal or a rotated square exists given a top-left vertex and its top-right counterpart."""
    # If offset is zero is the base case, if offset > 0 we (might) have a rotated square
    offset = top_right_vertex[0] - top_left_vertex[0]
    n = len(matrix)

    horizontal_offset = top_right_vertex[1] - top_left_vertex[1]
    if (
        top_right_vertex[0] + horizontal_offset < n
        and top_left_vertex[1] - offset >= 0
        and matrix[top_right_vertex[0] + horizontal_offset][top_right_vertex[1] - offset] == "#"
        and matrix[top_left_vertex[0] + horizontal_offset][top_left_vertex[1] - offset] == "#"
    ):
        return True


def count_squares_by_vertex(matrix: list[list[str]], top_left_vertex: tuple[int, int]) -> int:
    """Count squares (if any) of a given top-left vertex."""
    count = 0
    for i in range(top_left_vertex[0], len(matrix)):
        for j in range(top_left_vertex[1] + 1, len(matrix[0])):
            if matrix[i][j] == "#" and is_square(matrix, top_left_vertex, (i, j)):
                count += 1
    return count


def algorithm() -> int:
    """Algorithm for day 2 AOC problem (https://adventofcode.com/2026/day/3)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p3.txt"
    matrix = []
    with input_path.open(encoding="utf-8") as input_file:
        for line in input_file:
            matrix.append(list(line.strip()))

    result = 0
    for i, row in enumerate(matrix):
        for j, val in enumerate(row):
            if val == "#":
                result += count_squares_by_vertex(matrix, (i, j))

    return result


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
