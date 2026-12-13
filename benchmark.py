"""Compare solution runtimes with `uv run benchmark.py PROBLEM`.

Both solutions must print the same non-empty result.
"""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter


def time_solution(command: list[str], cwd: Path) -> tuple[float, str]:
    """Return wall-clock seconds and stripped stdout; raise if the command fails."""
    start = perf_counter()
    result = subprocess.run(
        command, cwd=cwd, stdout=subprocess.PIPE, text=True, check=True
    )
    return perf_counter() - start, result.stdout.strip()


def main() -> None:
    """Compile the Rust solution, compare results, and report matching runs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", type=int, help="Problem number, e.g. 1")
    args = parser.parse_args()
    if args.problem < 1:
        parser.error("problem number must be positive")

    root = Path(__file__).resolve().parent
    solution_name = f"sol{args.problem}"
    python_solution = root / "python" / f"{solution_name}.py"
    rust_solution = root / "rust" / "src" / f"{solution_name}.rs"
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
            python_time, python_output = time_solution(
                [sys.executable, str(python_solution)], python_solution.parent
            )
            python_output = "\n".join(
                line
                for line in python_output.splitlines()
                if not line.startswith("Execution time:")
            )
            rust_time, rust_output = time_solution(
                [str(executable)], rust_solution.parent
            )
    except (OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Benchmark failed: {error}\n")

    if not python_output or python_output != rust_output:
        parser.exit(
            1,
            f"Expected matching, non-empty results for problem {args.problem}.\n"
            f"Python: {python_output!r}\n"
            f"Rust:   {rust_output!r}\n",
        )

    print(f"Python: {python_time * 1000:.3f} ms")
    print(f"Rust:   {rust_time * 1000:.3f} ms")
    reduction = (1 - rust_time / python_time) * 100
    print(f"Rust runtime reduction vs Python: {reduction:.1f}%")


if __name__ == "__main__":
    main()
