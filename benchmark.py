"""Compare solution runtimes with `uv run benchmark.py PROBLEM`."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter


def time_solution(command: list[str], cwd: Path) -> float:
    """Return wall-clock seconds, including startup; raise if the command fails."""
    start = perf_counter()
    subprocess.run(command, cwd=cwd, stdout=subprocess.DEVNULL, check=True)
    return perf_counter() - start


def main() -> None:
    """Compile the selected Rust solution and print both execution times."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", type=int, help="Problem number, e.g. 1")
    args = parser.parse_args()
    if args.problem < 1:
        parser.error("problem number must be positive")

    root = Path(__file__).resolve().parent
    problem = f"p{args.problem}"
    python_solution = root / "python" / problem / "sol.py"
    rust_solution = root / "rust" / "src" / problem / "sol1.rs"
    for solution in (python_solution, rust_solution):
        if not solution.is_file():
            parser.error(f"solution not found: {solution.relative_to(root)}")

    try:
        with TemporaryDirectory() as temp_dir:
            executable = Path(temp_dir) / "solution"
            subprocess.run(
                ["rustc", "-O", str(rust_solution), "-o", str(executable)],
                check=True,
            )
            python_time = time_solution(
                [sys.executable, str(python_solution)], python_solution.parent
            )
            rust_time = time_solution([str(executable)], rust_solution.parent)
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Benchmark failed: {error}\n")

    print(f"Python: {python_time * 1000:.3f} ms")
    print(f"Rust:   {rust_time * 1000:.3f} ms")
    reduction = (1 - rust_time / python_time) * 100
    print(f"Rust runtime reduction vs Python: {reduction:.1f}%")


if __name__ == "__main__":
    main()
