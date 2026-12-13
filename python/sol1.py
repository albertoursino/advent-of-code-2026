from collections import Counter
from pathlib import Path
from time import perf_counter


def algorithm(most_common: bool, n: int) -> list[int]:
    """Algorithm for problem 1 of AOC26 (https://adventofcode.com/2026/day/1).

    Args:
        most_common: Whether to consider the most common elements (True) or the least common elements (False).
        n: The number of top elements to consider.

    Returns:
        The product of the top `n` most or least common elements as integers.
    """
    # Count the occurrences of each element in the input file
    count_dict: Counter[str] = Counter()
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p1.txt"
    with input_path.open(encoding="utf-8") as input_file:
        for row in input_file:
            if most_common:
                count_dict[row.rstrip("\n")] += 1
            else:
                count_dict[row.rstrip("\n")] -= 1

    # Gets the top `n` most common elements (or least common if `most_common` is False)
    top_ids = [row_id for row_id, _ in count_dict.most_common(n)]

    # Perform multiplication of the top `n` elements
    sol = 1
    for id in top_ids:
        sol *= int(id)

    return sol


start_time = perf_counter()
result = algorithm(False, 3)
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
