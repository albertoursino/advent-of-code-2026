from math import floor, sqrt
from pathlib import Path

C = 100000000000000


def find_first_pos(step: int, seed_len: int) -> int:
    return int(step * (step - 1) / 2) + seed_len


def find_m(index: int, seed_len: int) -> int:
    return floor((1 + sqrt(1 + 4 * (2 * index - 2 * seed_len))) / 2)


def find_char_at(index: int, seed: str) -> str:
    if index < len(seed):
        return seed[index]

    m = find_m(index, len(seed))
    first_pos = find_first_pos(m, len(seed))

    k = index - first_pos

    return find_char_at(2 * m - k - 2, seed)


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


print(algorithm())
