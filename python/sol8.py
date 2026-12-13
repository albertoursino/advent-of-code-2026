from math import floor, sqrt
from pathlib import Path
from time import perf_counter

C = 100000000000000


def find_first_pos(block_idx: int, seed_len: int) -> int:
    return int(block_idx * (block_idx - 1) / 2) + seed_len


def find_block_idx(index: int, seed_len: int) -> int:
    """Seed block is at index 0."""
    if index < seed_len:
        return 0
    return floor((1 + sqrt(1 + 4 * (2 * index - 2 * seed_len))) / 2)


def find_char_at(index: int, seed: str) -> str:
    if index < len(seed):
        return seed[index]

    block_idx = find_block_idx(index, len(seed))
    first_pos = find_first_pos(block_idx, len(seed))

    k = index - first_pos

    # block_idx == length of the copying block == m
    # the start idx of the block from where "index" got copied is at m - 1
    # since it was reversed we have to start from the end -> add additional m - 1 (remember m is also the length of the block)
    # k is just the offset
    new_idx = (block_idx - 1) + (block_idx - 1) - k

    return find_char_at(new_idx, seed)


def algorithm():
    """Algorithm for problem 8 of AOC26 (https://adventofcode.com/2026/day/8)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p8.txt"

    with input_path.open(encoding="utf-8") as input_file:
        inputs = input_file.read().split("\n")

    seed = inputs[0].split(" ")[1]
    start_idx = int(inputs[1].split(" ")[-1]) + C
    pass_len = int(inputs[2].split(" ")[-1])

    password = ""
    for i in range(start_idx - 1, start_idx - 1 + pass_len):
        password += find_char_at(i, seed)

    return password


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
