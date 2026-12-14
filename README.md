# Advent of Code 2026

![Advent of Code illustration](image.png)

## Usage

Run a solution with `uv run python/solN.py`, replacing `N` with the problem number. Each script prints the result followed by the algorithm's execution time in milliseconds.

## Benchmark

These times are for part 2 only.

| Day | Problem | Python algorithm time | Rust runtime (ms) |
| :---: | --- | ---: | ---: |
| 1 | [Dusty Shed](https://adventofcode.com/2026/day/1) | 1.231 ms | 1.681 ms |
| 2 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | 0.478 ms | 1.536 ms |
| 3 | [Foggy Forest](https://adventofcode.com/2026/day/3) | 0.191 s | |
| 4 | [Perilous Pier](https://adventofcode.com/2026/day/4) | 10.417 ms | |
| 5 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | 0.341 s | |
| 6 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | 75.514 ms | |
| 7 | [Lava Flows](https://adventofcode.com/2026/day/7) | 0.207 s | |
| 8 | [Word Pass](https://adventofcode.com/2026/day/8) | 0.492 ms | |
| 9 | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | 38.942 s | |
| 10 | [Icy Expanse](https://adventofcode.com/2026/day/10) | 2.419 s | |
| 11 | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | part 2 missing 🙁 | |
| 12 | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | 0.492 s | |

To reproduce a comparison, run `uv run benchmark.py 1` from the repository root, replacing `1` with the problem number; `rustc` must be available on `PATH`.
