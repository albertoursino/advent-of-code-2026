from pathlib import Path

from pulp import LpMinimize, LpProblem, LpVariable

INSTRUCTIONS = []


def get_relative_coordinates(instr: str) -> tuple[int, int]:
    if "from" not in instr:
        raise ValueError
    return (int(instr.split(",")[0].split(" ")[-1]), int(instr.split(",")[1].split(" ")[0]))


def get_variables(instr: str) -> list[str]:
    """Get variables in an instruction in order of appearance."""
    if "is at" in instr:
        return [instr.split(" ")[0]]
    elif "from" in instr:
        return [instr.split(" ")[0], instr.split(" ")[-1]]
    elif "between" in instr:
        return [instr.split(" ")[0], instr.split(" ")[-3], instr.split(" ")[-1]]


def get_related_instructions(name: str) -> list[str]:
    instrs = set()
    nodes_to_check: set = {name}
    visited: set = {name}
    while nodes_to_check:
        name = nodes_to_check.pop()
        for i in INSTRUCTIONS:
            names = get_variables(i)
            if name in names:
                instrs.add(i)
                for v in names:
                    if v not in visited:
                        visited.add(v)
                        nodes_to_check.add(v)
    return list(instrs)


def get_coordinates(name: str) -> tuple[float, float]:
    """Solve the related equations without requiring integer coordinates."""
    problem = LpProblem("FindCoordinates", LpMinimize)
    variables: dict[str, tuple[LpVariable, LpVariable]] = {}

    def get_with_set(name: str) -> tuple[LpVariable, LpVariable]:
        """Get or create a node's coordinate variables in this problem."""
        if name not in variables:
            variables[name] = (
                problem.add_variable(f"{name}_x", cat="Continuous"),
                problem.add_variable(f"{name}_y", cat="Continuous"),
            )
        return variables[name]

    problem += 0, f"Find coordinates of {name}"

    related_instructions = get_related_instructions(name)
    for i in related_instructions:
        vars = get_variables(i)
        if len(vars) == 1:
            v = vars[0]
            (x, y) = get_with_set(v)
            coo = i.split(" ")[-1].split(",")
            problem += x == int(coo[0])
            problem += y == int(coo[1])
        elif len(vars) == 2:
            v1, v2 = vars[0], vars[1]
            (x1, y1) = get_with_set(v1)
            (x2, y2) = get_with_set(v2)
            dx, dy = get_relative_coordinates(i)
            problem += x1 == x2 + dx
            problem += y1 == y2 + dy
        elif len(vars) == 3:
            v1, v2, v3 = vars[0], vars[1], vars[2]
            (x1, y1) = get_with_set(v1)
            (x2, y2) = get_with_set(v2)
            (x3, y3) = get_with_set(v3)
            problem += (x2 + x3) / 2 == x1
            problem += (y2 + y3) / 2 == y1

    status = problem.solve().status_str

    if status != "Optimal":
        raise RuntimeError(f"No optimal solution has been found: {status}")

    node_x, node_y = variables[name]
    solved_x, solved_y = node_x.value(), node_y.value()
    if solved_x is None or solved_y is None:
        raise RuntimeError(f"No solved coordinates for {name}")
    return int(solved_x), int(solved_y)


def algorithm():
    """Algorithm for problem 7 of AOC26 (https://adventofcode.com/2026/day/7)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p7.txt"
    global INSTRUCTIONS

    with input_path.open(encoding="utf-8") as input_file:
        INSTRUCTIONS = input_file.read().split("\n")

    return get_coordinates("SHOVEL")


sol = algorithm()
print(f"{sol[0]},{sol[1]}")
