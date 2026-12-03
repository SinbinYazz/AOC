from pathlib import Path

DATA = Path(__file__).parent / "data"

# Read the file into a list of strings; grid[y][x] gives the character at column x, row y
with open(DATA) as f:
    grid = [line.strip() for line in f if line.strip()]

height = len(grid)
width = len(grid[0])
count = 0

for y in range(height):
    for x in range(width - 1):              # only scan to end-1
        if grid[y][x] != "#":
            continue
        rows_below = height - 1 - y         # how many rows exist below this one
        stop = min(width, x + rows_below + 1)   # furthest x2 (exclusive) that could still make a square
        for x2 in range(x + 1, stop):       # sub loop only scans as far as the remaining rows allow
            if grid[y][x2] != "#":
                continue
            side = x2 - x
            y2 = y + side                   # always in bounds now
            # check remaining corners one at a time (and short-circuits)
            if grid[y2][x] == "#" and grid[y2][x2] == "#":
                count += 1

print(count)