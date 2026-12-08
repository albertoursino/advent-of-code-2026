from pathlib import Path

C = 0


def get_password(seed: str, start_idx: int, pass_len: int) -> str:
    password = [s for s in seed]
    i = 0
    # print(f"Seed: {password}")
    while len(password) < C + start_idx + pass_len:
        extension = reversed(password[i : 2 * i + 1])
        password.extend(extension)
        # print(f"Updated password: {password} ({len(password)=})")
        i += 1

    return "".join(password[C + start_idx - 1 : C + start_idx + pass_len - 1])


def algorithm():
    """Algorithm for problem 8 of AOC26 (https://adventofcode.com/2026/day/8)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p8.txt"

    with input_path.open(encoding="utf-8") as input_file:
        inputs = input_file.read().split("\n")

    seed = inputs[0].split(" ")[1]
    start_idx = int(inputs[1].split(" ")[-1])
    pass_len = int(inputs[2].split(" ")[-1])

    return get_password(seed, start_idx, pass_len)


print(algorithm())
