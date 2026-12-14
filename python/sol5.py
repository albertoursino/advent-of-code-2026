from pathlib import Path
from time import perf_counter


def change_num(num: int, btn: str) -> int:
    """Apply a calculator button to the current number."""
    if "/" in btn:
        return int(num / int(btn[btn.index("/") + 1 : len(btn) - 1]))
    if "*" in btn:
        out = num * int(btn[btn.index("*") + 1 : len(btn) - 1])
        if len(str(out)) <= 4:
            return out
        return num
    if "bksp" in btn:
        digits = str(num)
        if len(digits) > 1:
            return int(digits[:-1])
        else:
            return 0
    if "oct" in btn:
        digits = format(num, "o")
        if len(digits) <= 4:
            return int(digits)
        return num
    if "->" in btn:
        return int(str(num).replace(btn[1 : btn.index("-")], btn[btn.index(">") + 1 : len(btn) - 1]))
    else:
        digits = str(num) + btn[1 : len(btn) - 1]
        if len(digits) <= 4:
            return int(digits)
        return num


def test_change_num():
    num = 10
    assert change_num(num, "[/3]") == 3
    assert change_num(num, "[/1]") == 10
    assert change_num(num, "[oct]") == 12
    assert change_num(num, "[bksp]") == 1
    assert change_num(num, "[12]") == 1012
    assert change_num(num, "[*2]") == 20
    assert change_num(num, "[*0]") == 0
    assert change_num(num, "[1->0]") == 0
    assert change_num(num, "[*10000]") == 10

    print("All tests passed")


def get_unfolded_num(tracking: dict[int, bool]) -> int | None:
    """Return the first unexplored number, or None when all are explored."""
    for num, value in tracking.items():
        if not value:
            return num
    return None


def algorithm() -> int:
    """Algorithm for problem 5 of AOC26 (https://adventofcode.com/2026/day/5)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p5.txt"
    with input_path.open(encoding="utf-8") as input_file:
        buttons = (input_file.read()).split(" ")

    possible_nums = set()

    tracking = {0: False}
    while True:
        num = get_unfolded_num(tracking)
        if num is None:
            break
        for btn in buttons:
            new_btn = change_num(num, btn)
            possible_nums.add(new_btn)
            if new_btn not in tracking:
                tracking[new_btn] = False
        tracking[num] = True

    # Sum numbers
    result = 0
    for e in sorted(possible_nums):
        result += e

    return result


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
