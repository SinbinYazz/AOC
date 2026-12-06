import math
import sys
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).parent / "data"


def parse_connections(lines):
    """Map each light ID to the set of light IDs it is connected to."""
    connections = defaultdict(set)
    for line in lines:
        light, others = line.split("-", 1)
        light = int(light)
        for other in others.split(","):
            other = int(other)
            connections[light].add(other)            # connections aren't directional,
            connections[other].add(light)            # so record both directions
    return connections


def validate(connections):
    """Exit with an error unless the connection counts describe a square grid with an odd width."""
    total = len(connections)                         # number of lights, since IDs aren't contiguous
    w = math.isqrt(total)
    if w * w != total:
        sys.exit(f"{total} lights is not a square number")
    if w % 2 == 0:
        sys.exit(f"grid width {w} is not odd, so there is no exact middle light")

    widths = [len(group) for group in connections.values()]
    corners = widths.count(2)
    edges = widths.count(3)
    interior = widths.count(4)
    if corners != 4:
        sys.exit(f"expected 4 corners (2 connections), found {corners}")
    if edges != 4 * (w - 2):
        sys.exit(f"expected {4 * (w - 2)} edges (3 connections), found {edges}")
    if interior != (w - 2) ** 2:
        sys.exit(f"expected {(w - 2) ** 2} interior lights (4 connections), found {interior}")


def place(grid, x, y, light):
    """Write a light into the grid. The spot must be empty or already hold the same light."""
    current = grid[y][x]
    if current is None:
        grid[y][x] = light
    elif current != light:
        sys.exit(f"map is off: tried to put light {light} at ({x}, {y}) but light {current} is already there")


def other_neighbors(connections, light, prev):
    return [n for n in connections[light] if n != prev]


def walk(grid, connections, w, x, y, prev, cur, step, inward):
    """
    `prev` is already placed at (x, y). Walk along one edge of the grid, placing each edge light and the
    interior light next to it (the neighbor with 4 connections), until the last cell of the edge.
    Returns (prev, cur) for that last cell, which is a corner.
    """
    dx, dy = step
    ix, iy = inward
    while 0 <= x + dx < w and 0 <= y + dy < w:
        x, y = x + dx, y + dy
        place(grid, x, y, cur)
        if not (0 <= x + dx < w and 0 <= y + dy < w):
            break                                    # cur is the corner at the end of this edge
        others = other_neighbors(connections, cur, prev)
        inner = [n for n in others if len(connections[n]) == 4]
        along = [n for n in others if len(connections[n]) != 4]
        if len(inner) != 1 or len(along) != 1:
            sys.exit(f"map is off at ({x}, {y}): light {cur} has neighbors {sorted(others)} besides {prev}")
        place(grid, x + ix, y + iy, inner[0])        # one step in from the edge
        prev, cur = cur, along[0]                    # next light along the edge
    return prev, cur


def next_after_corner(connections, prev, corner):
    rest = other_neighbors(connections, corner, prev)
    if len(rest) != 1:
        sys.exit(f"map is off: corner light {corner} has unexpected neighbors {sorted(rest)} besides {prev}")
    return rest[0]


def build_grid(connections):
    w = math.isqrt(len(connections))
    grid = [[None] * w for _ in range(w)]

    # Pick a corner (a light with 2 connections) as (0, 0); its two connections go to (1, 0) and (0, 1)
    corner = next(light for light, group in connections.items() if len(group) == 2)
    a, b = connections[corner]
    place(grid, 0, 0, corner)

    # Outer border: top row, right column, left column, then bottom row
    prev, top_right = walk(grid, connections, w, 0, 0, corner, a, (1, 0), (0, 1))
    nxt = next_after_corner(connections, prev, top_right)
    walk(grid, connections, w, w - 1, 0, top_right, nxt, (0, 1), (-1, 0))

    prev, bottom_left = walk(grid, connections, w, 0, 0, corner, b, (0, 1), (1, 0))
    nxt = next_after_corner(connections, prev, bottom_left)
    walk(grid, connections, w, 0, w - 1, bottom_left, nxt, (1, 0), (0, -1))

    # The border walks also placed the next square in (width w - 2). Each square after that is found
    # from the one outside it: every non-corner light has exactly one connection not already accounted for.
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    center = (w - 1) // 2
    for r in range(1, center):
        for y in range(r, w - r):
            for x in range(r, w - r):
                top, bottom, left, right = y == r, y == w - 1 - r, x == r, x == w - 1 - r
                if not (top or bottom or left or right):
                    continue                         # inside this square, not on it
                if (top or bottom) and (left or right):
                    continue                         # corner of this square
                ix, iy = (0, 1) if top else (0, -1) if bottom else (1, 0) if left else (-1, 0)
                light = grid[y][x]
                if light is None:
                    sys.exit(f"map is off: ({x}, {y}) was never filled in")
                known = set()
                for dx, dy in directions:
                    if (dx, dy) != (ix, iy):
                        known.add(grid[y + dy][x + dx])
                if None in known:
                    sys.exit(f"map is off: a neighbor of ({x}, {y}) was never filled in")
                remaining = connections[light] - known
                if len(remaining) != 1:
                    sys.exit(f"map is off at ({x}, {y}): light {light} has unmatched connections {sorted(remaining)}")
                place(grid, x + ix, y + iy, remaining.pop())

    return grid


# Where three of the lights belong in the correct coordinate system
KNOWN_POSITIONS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
TARGET_LIGHT = 2026


def find_positions(grid):
    """Map each light ID to its (x, y) spot in our grid."""
    return {light: (x, y) for y, row in enumerate(grid) for x, light in enumerate(row)}


def find_orientation(positions):
    """
    Find the rotation/flip plus x and y shift that moves our grid onto the correct coordinates, using the
    three known lights. Returns (a, b, c, d, shift_x, shift_y) meaning:
        correct_x = a * x + b * y + shift_x
        correct_y = c * x + d * y + shift_y
    """
    # All 8 rotations/flips of a square grid
    orientations = []
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                orientations.append((0, sx, sy, 0) if swap else (sx, 0, 0, sy))

    first_light, (first_x, first_y) = next(iter(KNOWN_POSITIONS.items()))
    fx, fy = positions[first_light]
    for a, b, c, d in orientations:
        # shift needed to land the first known light in the right place
        shift_x = first_x - (a * fx + b * fy)
        shift_y = first_y - (c * fx + d * fy)
        # then every other known light has to land in the right place as well
        if all(
            (a * positions[light][0] + b * positions[light][1] + shift_x,
             c * positions[light][0] + d * positions[light][1] + shift_y) == target
            for light, target in KNOWN_POSITIONS.items()
        ):
            return a, b, c, d, shift_x, shift_y
    sys.exit("no rotation/flip and shift lines up all three known lights")


def apply_orientation(orientation, position):
    a, b, c, d, shift_x, shift_y = orientation
    x, y = position
    return a * x + b * y + shift_x, c * x + d * y + shift_y


if __name__ == "__main__":
    lines = [line.strip() for line in DATA.read_text().splitlines() if line.strip()]
    connections = parse_connections(lines)
    validate(connections)
    grid = build_grid(connections)

    middle = (len(grid) - 1) // 2
    print(f"middle light: {grid[middle][middle]}")

    positions = find_positions(grid)
    orientation = find_orientation(positions)
    x, y = apply_orientation(orientation, positions[TARGET_LIGHT])
    print(f"light {TARGET_LIGHT} belongs at: {x},{y}")

    for light in KNOWN_POSITIONS:
        known_x, known_y = apply_orientation(orientation, positions[light])
        print(f"light {light} after orientation: {known_x},{known_y}")