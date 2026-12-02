from pathlib import Path

ORDER = ["r", "o", "y", "g", "b", "v"]


def jump_length(current: str, new: str) -> str:
    current_index = ORDER.index(current)
    if current == new:
        # print(f"Jumping from {current} to {new}: {len(ORDER)}")
        return len(ORDER)
    if new in ORDER[current_index + 1 :]:
        # print(f"Jumping from {current} to {new}: {ORDER.index(new) - current_index}")
        return ORDER.index(new) - current_index
    # print(f"Jumping from {current} to {new}: {len(ORDER) - current_index + ORDER.index(new)}")
    return len(ORDER) - current_index + ORDER.index(new)


def algorithm():
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p2.txt"
    with input_path.open(encoding="utf-8") as input_file:
        program = list(input_file.read())

    result = 0
    current = "r"
    for p in program:
        result += jump_length(current, p)
        current = p

    return result


print(algorithm())
