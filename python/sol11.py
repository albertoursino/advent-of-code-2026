from pathlib import Path
from time import perf_counter

INT64_MIN: int = -(1 << 63)
INT64_MAX: int = (1 << 63) - 1

type Range = tuple[int, int]
type Ranges = dict[Range, int]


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


def get_acc_sign(instruction: str) -> str:
    if instruction.split(" ")[4] == "acc":
        return "-"
    return "+"


def get_inequality_info(instruction: str) -> tuple[str, int] | None:
    """Return the comparison operator and integer bound, or None if unconditional.

    Examples:
    - acc = acc + -31024041 if acc < -7537092 -> (<, -7537092)
    - acc = acc + -31024041 -> None
    """
    parts = instruction.split()
    if "if" not in parts:
        return None
    return parts[-2], int(parts[-1])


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


def get_ranges(sign: str, value: int) -> tuple[Range, Range]:
    """Return a tuple with respectively yes and no ranges."""
    if sign == ">":
        return (value + 1, INT64_MAX), (INT64_MIN, value)
    elif sign == "<":
        return (INT64_MIN, value - 1), (value, INT64_MAX)


def intersect(ranges: Ranges, target: Range) -> Ranges:
    """Interset `target` with each entry in `ranges` and return all the new ranges."""
    result: Ranges = {}
    for r, sols in ranges.items():
        minr = r[0]
        maxr = r[1]

        mint = target[0]
        maxt = target[1]

        if maxr < mint or maxt < minr:
            continue

        result[(max(mint, minr), min(maxr, maxt))] = sols

    return result


def invert_yes_range(range: Range, instruction: str) -> Range:
    """
    Examples:
    - xi = xi-1 + vi if xi-i < yi -> xi - vi < yi -> xi < yi + vi (just an offset)
    - xi = vi - xi-1 if xi-i < yi -> vi - xi < yi -> xi > vi - yi (change of the inequality sign)
    """
    vi = get_value(instruction)

    minr, maxr = range

    if minr == INT64_MIN and maxr == INT64_MAX:
        return range

    if get_acc_sign(instruction) == "+":
        if minr == INT64_MIN:
            return (minr, maxr + vi)
        elif maxr == INT64_MAX:
            return (minr + vi, maxr)
        else:
            return (minr + vi, maxr + vi)
    else:
        if minr == INT64_MIN:
            return (vi - maxr, INT64_MAX)
        elif maxr == INT64_MAX:
            return (INT64_MIN, vi - minr)
        else:
            return (vi - maxr, vi - minr)


def count_sols(r: Range, ranges: Ranges) -> int:
    """Sum the solution counts of ranges that fully cover the inclusive segment."""
    lower, upper = r
    return sum(sols for (start, end), sols in ranges.items() if start <= lower and upper <= end)


def merge_ranges(ranges: Ranges) -> Ranges:
    disjoint_ranges: Ranges = {}

    # Get all points that will define the disjoint ranges
    points: dict[int, set[str]] = {}
    for minr, maxr in ranges:
        points.setdefault(minr, set()).add("min")
        points.setdefault(maxr, set()).add("max")

    points = dict(sorted(points.items()))

    prev = None
    for actual in points.items():
        p, v = actual
        if v == {"min", "max"}:
            if prev is not None:
                start = prev[0] + 1 if prev[1] == {"max"} else prev[0]
                if start < p:
                    new_range = (start, p - 1)
                    sols = count_sols(new_range, ranges)
                    if sols:
                        disjoint_ranges[new_range] = sols
            single_range = (p, p)
            disjoint_ranges[single_range] = count_sols(single_range, ranges)
            prev = (p, {"max"})
            continue
        if prev is None:
            prev = actual
            continue

        if v == {"max"} and prev[1] == {"max"}:
            new_range = (prev[0] + 1, p)
            disjoint_ranges[new_range] = count_sols(new_range, ranges)
        elif v == {"min"} and prev[1] == {"max"}:
            if prev[0] + 1 < p:
                new_range = (prev[0] + 1, p - 1)
                sols = count_sols(new_range, ranges)
                if sols:
                    disjoint_ranges[new_range] = sols
        elif v == {"min"} and prev[1] == {"min"}:
            new_range = (prev[0], p - 1)
            disjoint_ranges[new_range] = count_sols(new_range, ranges)
        elif v == {"max"} and prev[1] == {"min"}:
            new_range = (prev[0], p)
            disjoint_ranges[new_range] = count_sols(new_range, ranges)

        prev = actual

    return disjoint_ranges


def find_num_solutions(simplified_instructions: list[str], output: int) -> int:
    """Find number of inputs the generates `output`.

    How to calculate the intervals:
        a. calculate ranges for the cases "yes" and "no"
        b. intersect each of the two new ranges with each range in the prev list
        c. invert the ranges resulting from the intersection of the "yes" case ranges
        d. merge ranges: save all disjoint intervals as new ranges, summing up the counts

    Args:
        simplified_instructions: instructions with only ifs except the last one.
    """
    ranges: dict[tuple[int, int], int] = {(INT64_MIN, INT64_MAX): 1}
    for e in simplified_instructions:
        x = get_inequality_info(e)
        if x is None:
            num_sols = 0
            value = get_value(e)
            if e.split(" ")[4] == "acc":
                for r, v in ranges.items():
                    if value - r[0] == output:
                        num_sols += v
            else:
                for r, v in ranges.items():
                    if r[0] + value == output:
                        num_sols += v
            return num_sols

        sign, value = x

        yes_range, no_range = get_ranges(sign, value)

        ranges_to_merge = intersect(ranges, no_range)
        intersected_yes_ranges = intersect(ranges, yes_range)

        for r, sols in intersected_yes_ranges.items():
            target = invert_yes_range(r, e)
            ranges_to_merge[target] = ranges_to_merge.get(target, 0) + sols

        ranges = merge_ranges(ranges_to_merge)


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

    return find_num_solutions(simplified, 2026)


start_time = perf_counter()
result = algorithm()
execution_time = perf_counter() - start_time
print(result)
print(f"Execution time: {execution_time * 1000:.3f} ms")
