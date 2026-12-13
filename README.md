# Advent of Code 2026

## Running Python solutions

Run a solution with `uv run python python/solN.py`, replacing `N` with the problem number. Each script prints the result followed by the algorithm's execution time in milliseconds.

## Python and Rust runtimes

Python times are single-run algorithm timings reported by the scripts on this machine, shown in milliseconds below 100 ms and seconds for longer runs. Rust times are the existing benchmark measurements and use a different timing method.

| Problem | Python algorithm time | Rust runtime (ms) |
| --- | ---: | ---: |
| 1 | 1.231 ms | 1.681 ms |
| 2 | 0.478 ms | 1.536 ms |
| 3 | 0.191 s | |
| 4 | 10.417 ms | |
| 5 | 0.341 s | |
| 6 | 75.514 ms | |
| 7 | 0.207 s | |
| 8 | 0.492 ms | |
| 9 | 38.942 s | |
| 10 | 2.419 s | |
| 11 | 0.689 ms (part 2 missing) | |
| 12 | 0.492 s | |

To reproduce a comparison, run `uv run benchmark.py 1` from the repository root, replacing `1` with the problem number; `rustc` must be available on `PATH`.
