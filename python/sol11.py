from pathlib import Path


def get_value(instruction: str) -> int:
    """Return the signed integer operand, ignoring any trailing condition.

    Examples:
    - acc = acc + 241 -> 241
    - acc = -221484783 - acc -> -221484783
    - acc = acc + -31024041 if acc < -7537092 -> -31024041
    - acc = -221484783 - acc if acc < -110742391 -> -221484783
    """
    left, _, right = instruction.split()[2:5]
    return int(right if left == "acc" else left)


def simplify_unconditional_instructions(instructions: list[str]) -> str:
    actual = instructions[0]
    for i in range(1, len(instructions)):
        next_instr = instructions[i]
        a = actual.split(" ")
        n = next_instr.split(" ")
        if "-" in a and "+" in n:
            actual = f"acc = {get_value(actual) + get_value(next_instr)} - acc"
        if "-" in a and "-" in n:
            actual = f"acc = acc + {get_value(next_instr) - get_value(actual)}"
        if "+" in a and "+" in n:
            actual = f"acc = acc + {get_value(actual) + get_value(next_instr)}"
        if "+" in a and "-" in n:
            actual = f"acc = {get_value(next_instr) - get_value(actual)} - acc"

    return actual


def apply_simple_offsets(instructions: list[str]) -> list[str]:
    """Fold unconditional additions into later instructions without changing the output."""
    simplified = []
    offset = 0
    for instruction in instructions:
        parts = instruction.split()
        value = get_value(instruction)
        if "if" in parts:
            limit = int(parts[-1]) - offset
            operation = f"acc + {value}" if parts[3] == "+" else f"{value - 2 * offset} - acc"
            simplified.append(f"acc = {operation} if acc {parts[-2]} {limit}")
        elif parts[3] == "+":
            offset += value
        else:
            simplified.append(f"acc = {value - offset} - acc")
            offset = 0

    if offset:
        simplified.append(f"acc = acc + {offset}")
    return simplified


def apply_offsets_with_sign_change(instructions: list[str]) -> list[str]:
    """Move unconditional reflections and offsets to a single final instruction."""
    simplified = []
    # The original accumulator is direction * acc + offset.
    direction = 1
    offset = 0
    for instruction in instructions:
        parts = instruction.split()
        value = get_value(instruction)
        if "if" in parts:
            comparison = parts[-2]
            limit = direction * (int(parts[-1]) - offset)
            if direction == -1:
                comparison = "<" if comparison == ">" else ">"
            if parts[3] == "+":
                operation = f"acc + {direction * value}"
            else:
                operation = f"{direction * (value - 2 * offset)} - acc"
            simplified.append(f"acc = {operation} if acc {comparison} {limit}")
        elif parts[3] == "+":
            offset += value
        else:
            direction = -direction
            offset = value - offset

    if direction == -1:
        simplified.append(f"acc = {offset} - acc")
    elif offset:
        simplified.append(f"acc = acc + {offset}")
    return simplified


def count_starting_values(instructions: list[str], last_value: int) -> int:
    count = 0

    to_evaluate: set[tuple[int, int]] = {(last_value, len(instructions) - 1)}  # {(number, instruction_idx)}

    while len(to_evaluate) > 0:
        value, idx = to_evaluate.pop()
        for i in range(idx - 1, -1, -1):
            pass


def algorithm():
    """Algorithm for problem 11 of AOC26 (https://adventofcode.com/2026/day/11)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p11.txt"

    instructions: list[str] = []
    with input_path.open(encoding="utf-8") as input_file:
        instructions = input_file.read().split("\n")

    # Simplify unconditional runs; each condition needs the accumulator at its own step.
    simplified = []
    to_simplify = []
    for e in instructions:
        if "if" in e:
            if len(to_simplify) > 0:
                simplified.append(simplify_unconditional_instructions(to_simplify))
                to_simplify = []
            simplified.append(e)
        else:
            to_simplify.append(e)
    if len(to_simplify) > 0:
        simplified.append(simplify_unconditional_instructions(to_simplify))

    simplified = apply_simple_offsets(simplified)
    simplified = apply_offsets_with_sign_change(simplified)

    with Path("output.txt").open("w") as f:
        for e in simplified:
            f.write(f"{e}\n")


print(algorithm())
