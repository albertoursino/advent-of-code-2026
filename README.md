# Advent of Code 2026

## Running Python solutions

Run a solution with `uv run python python/solN.py`, replacing `N` with the problem number. Each script prints the result followed by the algorithm's execution time in milliseconds.

## Python and Rust runtimes

Python times are single-run algorithm timings reported by the scripts on this machine, shown in milliseconds below 100 ms and seconds for longer runs. Rust times are the existing benchmark measurements and use a different timing method.

| Problem | Python algorithm time | Rust runtime (ms) |
| --- | ---: | ---: |
| [Dusty Shed](https://adventofcode.com/2026/day/1) | 1.231 ms | 1.681 ms |
| [Fulminating Farmland](https://adventofcode.com/2026/day/2) | 0.478 ms | 1.536 ms |
| [Foggy Forest](https://adventofcode.com/2026/day/3) | 0.191 s | |
| [Perilous Pier](https://adventofcode.com/2026/day/4) | 10.417 ms | |
| [Rhythmic Factory](https://adventofcode.com/2026/day/5) | 0.341 s | |
| [Obscured Airfield](https://adventofcode.com/2026/day/6) | 75.514 ms | |
| [Lava Flows](https://adventofcode.com/2026/day/7) | 0.207 s | |
| [Word Pass](https://adventofcode.com/2026/day/8) | 0.492 ms | |
| [Peaceful Parlor](https://adventofcode.com/2026/day/9) | 38.942 s | |
| [Icy Expanse](https://adventofcode.com/2026/day/10) | 2.419 s | |
| [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | part 2 missing 🙁 | |
| [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | 0.492 s | |

To reproduce a comparison, run `uv run benchmark.py 1` from the repository root, replacing `1` with the problem number; `rustc` must be available on `PATH`.
