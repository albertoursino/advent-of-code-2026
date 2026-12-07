from pathlib import Path
from typing import Literal

# --- COMMON ---
INSTRUCTIONS = []
HEIGHT = 0
COORDINATES: dict[str, tuple[int, int] | Literal["dead"]] = {}


def get_instr_or_coordinates(instr: str) -> tuple[int, int] | str:
    """Return coordinates or the instructions back."""
    if "is at" in instr:
        return (int(instr.split(",")[0].split(" ")[-1]), int(instr.split(",")[-1]))
    return instr


def get_children(instr: str) -> list[str]:
    """Return single node if relative position instr or two nodes if in between instr."""
    if "is at" in instr:
        raise ValueError
    elif "from" in instr:
        return [instr.split(" ")[-1]]
    elif "between" in instr or "lr" in instr:
        n1 = instr.split(" ")[-3]
        n2 = instr.split(" ")[-1]
        return [n1, n2]


def get_relative_coordinates(instr: str) -> tuple[int, int]:
    if "from" not in instr:
        raise ValueError
    return (int(instr.split(",")[0].split(" ")[-1]), int(instr.split(",")[1].split(" ")[0]))


def find_instrs(node: str) -> list[str]:
    out = []
    for e in INSTRUCTIONS:
        if node == e.split(" ")[0]:
            out.append(e)
    if len(e) == 0:
        raise ValueError("Node not found")
    return out


def in_between(node1: str, node2: str) -> tuple[int, int]:
    """Return the midpoint of two known positions."""
    first, second = COORDINATES[node1], COORDINATES[node2]
    if not isinstance(first, tuple) or not isinstance(second, tuple):
        raise ValueError(f"Expected coordinates for {node1!r} and {node2!r}")
    return (int((first[0] + second[0]) / 2), int((first[1] + second[1]) / 2))


def relative(known_node: str, relative_coo: tuple[int, int]) -> tuple[int, int]:
    """Apply an offset to a known position."""
    position = COORDINATES[known_node]
    if not isinstance(position, tuple):
        raise ValueError(f"Expected coordinates for {known_node!r}")
    return (position[0] + relative_coo[0], position[1] + relative_coo[1])


# --- PART 1 ---
TREE: dict[int, dict[str, list[str] | tuple[int, int] | tuple[str, tuple[int, int]]]] = {}


def build_tree_for_shovel():
    global HEIGHT

    root = "SHOVEL"

    # Find root in the list
    x = get_instr_or_coordinates(find_instrs(root)[0])
    # print(f"Found root {root} with instructions: {x}")
    if isinstance(x, tuple):
        TREE[HEIGHT] = {root: x}
        HEIGHT = 1
        return
    else:
        new_childs = get_children(x)
        # print(f"New child(s) from 'SHOVEL' -> {new_childs}")
        if len(new_childs) == 1:
            if HEIGHT not in TREE:
                TREE[HEIGHT] = {root: (new_childs[0], get_relative_coordinates(x))}
            else:
                TREE[HEIGHT][root] = (new_childs[0], get_relative_coordinates(x))
        else:
            if HEIGHT not in TREE:
                TREE[HEIGHT] = {root: new_childs}
            else:
                TREE[HEIGHT][root] = new_childs

    parents = {root}
    next_gen = set()
    HEIGHT = 1
    while parents:
        p = parents.pop()
        children = TREE[HEIGHT - 1][p]
        # print(f"Checking children of {p}: {children}...")
        if isinstance(children, tuple):
            children = [children[0]]
        for c in children:
            # print(f"Checking child of {p}: {c}...")
            x = get_instr_or_coordinates(find_instrs(c)[0])
            if isinstance(x, tuple):
                # print(f"Pure coordinate for {c} -> {x}")
                if HEIGHT not in TREE:
                    TREE[HEIGHT] = {c: x}
                else:
                    TREE[HEIGHT][c] = x
            else:
                new_childs = get_children(x)
                # print(f"New child(s) from {c} -> {new_childs}")
                if len(new_childs) == 1:
                    if HEIGHT not in TREE:
                        TREE[HEIGHT] = {c: (new_childs[0], get_relative_coordinates(x))}
                    else:
                        TREE[HEIGHT][c] = (new_childs[0], get_relative_coordinates(x))
                else:
                    if HEIGHT not in TREE:
                        TREE[HEIGHT] = {c: new_childs}
                    else:
                        TREE[HEIGHT][c] = new_childs
                next_gen.add(c)
            # print(f"Updated TREE: {TREE}")

        if len(parents) == 0:
            parents = next_gen.copy()
            next_gen = set()
            HEIGHT += 1


def solve_tree_for_shovel():
    """Populate coordinates dict."""
    for i in range(HEIGHT - 1, -1, -1):
        # print(f"Evaluating nodes at height: {i}...")
        nodes = TREE[i]
        for node, value in nodes.items():
            # print(f"Calculaing coordinates for node: {node} (value: {value})...")
            if isinstance(value, tuple) and all(isinstance(x, int) for x in value):
                COORDINATES[node] = value
            elif isinstance(value, list):
                COORDINATES[node] = in_between(value[0], value[1])

            else:
                COORDINATES[node] = relative(value[0], value[1])


# --- PART 2 ---
QUANTUM_TREE: dict[int, list[tuple]] = {}


def get_close_instructions(node: str) -> list[str]:
    """Read `INSTRUCTIONS` and get all close instructions of `node`.

    Example of close instructions if `node` = X:

    - X is between RDJ and CM
    - A is -1,-262 from X
    - A is between X and B

    Matches the whole node name, so XX does not match X.
    """
    return [instr for instr in INSTRUCTIONS if node in instr.split()]


def convert_instr(root: str, instr: str) -> str:
    """Rewrite a relative or between instruction with root as its subject.

    Args:
        root: Node whose position the instruction should describe.
        instr: A relative offset or between instruction involving root.

    Returns:
        The original instruction if root is already its subject, a reversed
        offset, or an ``lr`` instruction that leaves the direction unresolved.

    Raises:
        ValueError: If the instruction cannot be rewritten for root.
    """
    words = instr.split()
    match words:
        case [node, "is", _, "from", reference]:
            if node == root:
                return instr
            if reference == root:
                dx, dy = get_relative_coordinates(" ".join(words))
                return f"{root} is {-dx:+d},{-dy:+d} from {node}"
        case [node, "is", "between", left, "and", right]:
            if node == root:
                return instr
            if root in (left, right):
                other = right if root == left else left
                return f"{root} lr of {node} and {other}"

    raise ValueError(f"Cannot rewrite {instr!r} for {root!r}")


def add_midpoint_aliases() -> None:
    """Append zero-offset instructions for triplets that share a midpoint and endpoint.

    Made by AI.
    """
    endpoints: dict[tuple[str, str], str] = {}
    existing = set(INSTRUCTIONS)
    additions: list[str] = []

    for instr in INSTRUCTIONS:
        match instr.split():
            case [midpoint, "is", "between", left, "and", right]:
                for shared, other in ((left, right), (right, left)):
                    first = endpoints.setdefault((midpoint, shared), other)
                    if first == other:
                        continue
                    alias = f"{other} is +0,+0 from {first}"
                    reverse = f"{first} is +0,+0 from {other}"
                    if alias not in existing and reverse not in existing:
                        additions.append(alias)
                        existing.add(alias)

    INSTRUCTIONS.extend(additions)


def build_quantum_tree(root: str) -> None:
    """Add midpoint aliases, then build the dependency tree for root."""
    add_midpoint_aliases()
    visited = {root}

    global HEIGHT
    parents = {root}
    next_gen = set()
    while parents:
        p = parents.pop()
        # print(f"Checking parent {p}...")
        close_instructions = get_close_instructions(p)
        # print(f"Close instructions: {close_instructions}")
        dead = True
        for ci in close_instructions:
            # print(f"Processing instr: {ci}...")
            x = get_instr_or_coordinates(ci)
            if isinstance(x, tuple):
                if HEIGHT not in QUANTUM_TREE:
                    QUANTUM_TREE[HEIGHT] = [(p, x)]
                else:
                    QUANTUM_TREE[HEIGHT].append((p, x))
                dead = False
            else:
                x = convert_instr(p, ci)
                # print(f"Converted instr: {x}")
                childs = get_children(x)
                dead = False
                if HEIGHT not in QUANTUM_TREE:
                    QUANTUM_TREE[HEIGHT] = [(p, childs)]
                else:
                    QUANTUM_TREE[HEIGHT].append((p, childs))
                for c in childs:
                    if c not in visited:
                        next_gen.add(c)
                        visited.add(c)
        if dead:
            if HEIGHT not in QUANTUM_TREE:
                QUANTUM_TREE[HEIGHT] = [(p, "dead")]
            else:
                QUANTUM_TREE[HEIGHT].append((p, "dead"))
        if len(parents) == 0:
            HEIGHT += 1
            # print(f"Next gen: {next_gen}")
            parents = next_gen.copy()
            next_gen = set()
        # print(f"Updated QUANTUM_TREE: {QUANTUM_TREE}")
        # print(f"Visited nodes: {visited}")


def find_instr_relative(node1: str, node2: str) -> list[str]:
    """Return all relative instructions between node1 and node2 in input order."""
    nodes = {node1, node2}
    matches: list[str] = []
    for instr in INSTRUCTIONS:
        match instr.split():
            case [subject, "is", _, "from", reference] if {subject, reference} == nodes:
                matches.append(instr)
    return matches


def find_instr_triplet(node1: str, node2: str, node3: str) -> list[str]:
    """Return all matching 'between' instructions, regardless of node order."""
    nodes = sorted((node1, node2, node3))
    matches: list[str] = []
    for instr in INSTRUCTIONS:
        match instr.split():
            case [subject, "is", "between", left, "and", right]:
                if sorted((subject, left, right)) == nodes:
                    matches.append(instr)
    return matches


def calculate_triplet(root: str, instr: str) -> tuple[int, int] | Literal["dead"]:
    """Calculate the coordinates of root from two known points.

    Args:
        root: Node whose coordinates to calculate.
        instr: A converted 'between' or 'lr' instruction for root.

    Returns:
        The coordinates of root, or "dead" if either required node is dead.
        In an 'lr' instruction, the first node is the midpoint and the
        second is the known endpoint.

    Raises:
        KeyError: If a required node is missing from COORDINATES.
        ValueError: If instr is not a triplet for root.
    """
    match instr.split():
        case [subject, "is", "between", first, "and", second] if subject == root:
            is_between = True
        case [subject, "lr", "of", first, "and", second] if subject == root:
            is_between = False
        case _:
            raise ValueError(f"Expected a triplet instruction for {root!r}: {instr!r}")

    first_position, second_position = COORDINATES[first], COORDINATES[second]
    if not isinstance(first_position, tuple) or not isinstance(second_position, tuple):
        return "dead"
    if is_between:
        return in_between(first, second)

    mx, my = first_position
    ex, ey = second_position
    return (2 * mx - ex, 2 * my - ey)


def solve_quantum_tree() -> None:
    """Resolve positions from absolute, relative, and midpoint instructions."""
    # Load absolute coordinates before solving relations
    for i in range(HEIGHT):
        relations = QUANTUM_TREE[i]
        for r in relations:
            node = r[0]
            value = r[1]
            if isinstance(value, tuple):
                COORDINATES[node] = value

    # print(f"Updated coordinates: {COORDINATES}")

    while True:
        update = False

        for i in range(HEIGHT):  # Process relative instruction
            relations = QUANTUM_TREE[i]
            for r in relations:
                node = r[0]
                value = r[1]
                if node not in COORDINATES and len(value) == 1 and value[0] in COORDINATES:
                    update = True
                    # print(f"Processing relation: {r}...")
                    instr = find_instr_relative(node, value[0])[0]
                    # print(f"Relative instructions: {instr}")
                    instr = convert_instr(node, instr)
                    COORDINATES[node] = relative(value[0], get_relative_coordinates(instr))
                    # print(f"Updated coordinates: {COORDINATES}")

        for i in range(HEIGHT):  # Process triplets
            relations = QUANTUM_TREE[i]
            for r in relations:
                node = r[0]
                value = r[1]
                if node not in COORDINATES and len(value) == 2:
                    if any(child not in COORDINATES for child in value):
                        continue
                    # print(f"Processing relation: {r}...")
                    instr = find_instr_triplet(node, value[0], value[1])[0]
                    # print(f"Found instructions: {instr}")
                    COORDINATES[node] = calculate_triplet(node, convert_instr(node, instr))
                    update = True
                    # print(f"Updated coordinates: {COORDINATES}")

        if update:
            continue

        # A known midpoint and an offset between its endpoints fix both endpoints (made by AI)
        for instr in INSTRUCTIONS:
            match instr.split():
                case [midpoint, "is", "between", left, "and", right]:
                    position = COORDINATES.get(midpoint)
                    if not isinstance(position, tuple):
                        continue
                    if left in COORDINATES or right in COORDINATES:
                        continue
                    offsets = find_instr_relative(left, right)
                    if not offsets:
                        continue

                    dx, dy = get_relative_coordinates(convert_instr(left, offsets[0]))
                    if dx % 2 or dy % 2:
                        raise ValueError(f"Expected an even endpoint offset for {instr!r}")
                    mx, my = position
                    COORDINATES[left] = (mx + dx // 2, my + dy // 2)
                    COORDINATES[right] = (mx - dx // 2, my - dy // 2)
                    update = True

        if not update:
            break


# -------------------------


def algorithm():
    """Algorithm for problem 7 of AOC26 (https://adventofcode.com/2026/day/7)."""
    input_path = Path(__file__).resolve().parents[1] / "inputs" / "p7.txt"
    global INSTRUCTIONS

    with input_path.open(encoding="utf-8") as input_file:
        INSTRUCTIONS = input_file.read().split("\n")

    # build_tree_for_shovel()
    # solve_tree()
    # print(TREE)
    # print(COORDINATES)
    # return COORDINATES["SHOVEL"]

    root = "RDJ"

    build_quantum_tree(root)
    # print(QUANTUM_TREE)
    solve_quantum_tree()
    position = COORDINATES.get(root)
    if not isinstance(position, tuple):
        raise ValueError(f"Could not resolve coordinates for {root!r}")
    print(position)


print(algorithm())
