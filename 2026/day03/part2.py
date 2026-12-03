from pathlib import Path

DATA = Path(__file__).parent / "data"

def count_squares(grid):
    height = len(grid)
    width = len(grid[0])
    count = 0

    for y in range(height):
        for x in range(width - 1):                  # first tree (top-left-ish corner), needs room for dx >= 1
            if grid[y][x] != "#":
                continue

            # Second tree is at (x + dx, y + dy): right or down-right, never straight down.
            # Remaining corners come from turning the edge vector (dx, dy) 90 degrees:
            #   D = (x - dy, y + dx)
            #   C = (x + dx - dy, y + dy + dx)
            for dx in range(1, width - x):          # x + dx stays inside the right edge
                max_dy = min(x, height - 1 - y - dx)  # x - dy >= 0, and y + dy + dx stays above the bottom edge
                for dy in range(0, max_dy + 1):     # empty range if max_dy < 0
                    if grid[y + dy][x + dx] != "#":
                        continue
                    # check remaining corners one at a time (and short-circuits)
                    if grid[y + dx][x - dy] == "#" and grid[y + dy + dx][x + dx - dy] == "#":
                        count += 1

    return count


if __name__ == "__main__":
    with open(DATA) as f:
        grid = [line.strip() for line in f if line.strip()]
    print(count_squares(grid))