import sys
from collections import deque
from math import prod
from pathlib import Path

DATA = Path(__file__).parent / "data"

MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def parse_regions(text):
    """Split the input on blank lines. Returns a list of regions, each a list of row strings."""
    regions, current = [], []
    for line in text.splitlines():
        line = line.strip()
        if line:
            current.append(line)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return regions


def find_robots(region):
    """Starting (x, y) of every robot in the region."""
    return [(x, y) for y, row in enumerate(region) for x, tile in enumerate(row) if tile == "@"]


def bfs(region, start):
    """
    Breadth-first search from start. The first shelter reached is the goal.
    Returns the instruction string (U/D/L/R) for the shortest path, or None if no shelter is reachable.
    """
    queue = deque([start])
    came_from = {start: None}                    # cell -> (previous cell, move letter used to enter it)
    while queue:
        x, y = queue.popleft()
        if region[y][x] == "S":
            moves = []
            cell = (x, y)
            while came_from[cell] is not None:
                cell, letter = came_from[cell]
                moves.append(letter)
            return "".join(reversed(moves))
        for letter, (dx, dy) in MOVES.items():
            nx, ny = x + dx, y + dy
            if (0 <= ny < len(region) and 0 <= nx < len(region[ny])
                    and region[ny][nx] != "#" and (nx, ny) not in came_from):
                came_from[(nx, ny)] = ((x, y), letter)
                queue.append((nx, ny))
    return None


if __name__ == "__main__":
    regions = parse_regions(DATA.read_text())
    instructions = {}                            # (region number, (x, y) start) -> instruction string
    failures = []
    region_totals = []

    for number, region in enumerate(regions, start=1):
        total = 0
        for start in find_robots(region):
            moves = bfs(region, start)
            if moves is None:
                failures.append((number, start))
                continue
            instructions[(number, start)] = moves
            total += len(moves)
        region_totals.append(total)
        print(f"Region {number}: {total} moves")

    if failures:
        for number, (x, y) in failures:
            print(f"No path to a shelter: region {number}, robot starting at ({x}, {y})")
        sys.exit("Not every robot can reach a shelter, so no answer is given.")

    print(f"Answer: {prod(region_totals)}")