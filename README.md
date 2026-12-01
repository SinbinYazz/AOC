# Advent of Code

My solutions to [Advent of Code](https://adventofcode.com), in Python.

## Layout

```
<year>/
  day01/
    part1.py       # solution to part 1
    part2.py       # solution to part 2
    data           # my puzzle input (gitignored)
  day02/
    solution.py    # used when one script answers both parts
    data
```

- Days are zero-padded (`day01`, `day02`, ... `day25`) so they sort correctly.
- When one script solves both parts, it's named `solution.py` instead of `part1.py` / `part2.py`.

## Running a solution

Scripts read `data` from the same folder as the script, so they can be run from anywhere:

```
python 2026/day01/part1.py
```

New solutions should locate their input the same way: `Path(__file__).parent / "data"`.

## Puzzle inputs

Inputs are not committed, at the request of the AoC author. To run a solution,
save your own input from `https://adventofcode.com/<year>/day/<day>/input` as `data` in that day's folder.
