import sys
from pathlib import Path

DATA = Path(__file__).parent / "data"

# Bitmap order is N E S W, so N = 1000, E = 0100, S = 0010, W = 0001
N, E, S, W = 0b1000, 0b0100, 0b0010, 0b0001

SYMBOL_BITS = {
    "#": None,          # ground: never connects, never counted as an unknown
    ".": 0b0000,        # damaged: unknown for now, tracked in the worklist
    "F": S | E,         # 0110
    "7": S | W,         # 0011
    "J": N | W,         # 1001
    "L": N | E,         # 1100
    "-": E | W,         # 0101
    "|": N | S,         # 1010
}

# For each side of a cell: (column offset, row offset) of the neighbor there, and which bit of that
# neighbor points back at the cell. Row 0 is the top of the grid. The side's own bit in the cell's
# frame is 0b1000 >> index.
NEIGHBORS = [
    ((0, -1), S),       # the cell above connects to us with its S end
    ((1, 0), W),        # the cell to the right connects to us with its W end
    ((0, 1), N),        # the cell below connects to us with its N end
    ((-1, 0), E),       # the cell to the left connects to us with its E end
]


SYMBOL_FOR_BITS = {bits: symbol for symbol, bits in SYMBOL_BITS.items() if bits}

# Base print time in microseconds for each symbol
PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}



def to_symbols(grid, unsolved):
    """Convert the bitmaps back to symbols. None is '#', and a still-unsolved cell is '.'."""
    unsolved = set(unsolved)
    rows = []
    for y, row in enumerate(grid):
        chars = []
        for x, bits in enumerate(row):
            if (x, y) in unsolved:
                chars.append(".")
            elif bits is None:
                chars.append("#")
            else:
                chars.append(SYMBOL_FOR_BITS.get(bits, "?"))
        rows.append("".join(chars))
    return "\n".join(rows)


def parse_grid(lines):
    """Translate each symbol to its bitmap. Returns the grid (grid[y][x]) and the worklist of damaged (x, y)."""
    grid = []
    worklist = []
    for y, line in enumerate(lines):
        row = []
        for x, symbol in enumerate(line):
            row.append(SYMBOL_BITS[symbol])
            if symbol == ".":
                worklist.append((x, y))
        grid.append(row)
    return grid, worklist


def fix_corners(grid, worklist):
    """
    A damaged cell in a corner of the board can only be one shape: top left F, top right 7, bottom left L,
    bottom right J. Fix those and return the worklist without them.
    """
    last_y = len(grid) - 1
    last_x = len(grid[0]) - 1
    corners = {
        (0, 0): SYMBOL_BITS["F"],
        (last_x, 0): SYMBOL_BITS["7"],
        (0, last_y): SYMBOL_BITS["L"],
        (last_x, last_y): SYMBOL_BITS["J"],
    }
    remaining = []
    for x, y in worklist:
        if (x, y) in corners:
            grid[y][x] = corners[(x, y)]
        else:
            remaining.append((x, y))
    return remaining


def neighbor_masks(grid, x, y):
    """
    Returns (connected, unknown) in this cell's own N E S W frame.
      connected: a bit for each neighbor that points at us
      unknown:   a bit for each neighbor that is still damaged (0)
    Off-grid neighbors and '#' (None) are skipped: they never connect and never count as unknown.
    """
    connected = unknown = 0
    for i, ((dx, dy), facing_us) in enumerate(NEIGHBORS):
        side = 0b1000 >> i
        nx, ny = x + dx, y + dy
        if not (0 <= ny < len(grid) and 0 <= nx < len(grid[ny])):
            continue                             # off-grid
        cell = grid[ny][nx]
        if cell is None:
            continue                             # '#'
        if cell == 0:
            unknown |= side                      # still damaged
        elif cell & facing_us:
            connected |= side
    return connected, unknown


def repair(grid, worklist):
    """
    Work the worklist in passes. For each damaged cell, build the connected and unknown masks:
      more than 2 connected                -> something is wrong with the board, stop
      exactly 2 connected                  -> the cell is the connected mask
      exactly 1 connected, 1 unknown       -> the cell is connected | unknown (elimination)
      anything else                        -> leave it for the next pass
    Stops when a whole pass solves nothing. Returns whatever is still unsolved.
    """
    while worklist:
        next_pass = []
        for x, y in worklist:
            connected, unknown = neighbor_masks(grid, x, y)
            connections = connected.bit_count()

            if connections > 2:
                sys.exit(f"{connections} neighbors connect to the damaged cell at ({x}, {y}): "
                         f"{connected:04b}")
            if connections == 2:
                grid[y][x] = connected
            elif connections + unknown.bit_count() == 2:
                grid[y][x] = connected | unknown
            else:
                next_pass.append((x, y))

        if len(next_pass) == len(worklist):
            break                                # a whole pass solved nothing
        worklist = next_pass
    return worklist                              # whatever is still unsolved


def total_print_time(grid):
    """Sum base_time * position_factor over every defined cell. '#' (None) and unsolved (0) cells are skipped."""
    total = 0
    for y, row in enumerate(grid):
        for x, bits in enumerate(row):
            if not bits:
                continue
            position_factor = 1 + y + 1000 * x
            total += PRINT_TIMES[SYMBOL_FOR_BITS[bits]] * position_factor
    return total

if __name__ == "__main__":
    lines = [line.strip() for line in DATA.read_text().splitlines() if line.strip()]
    grid, worklist = parse_grid(lines)
    PRINT_GRID = len(grid) <= 10                 # print the board before and after repair (only useful for small test boards)
    print(f"{len(worklist)} damaged cells to repair")
    worklist = fix_corners(grid, worklist)
    remaining = repair(grid, worklist)
    print(f"{len(remaining)} damaged cells still unsolved")
    print(f"Total print time: {total_print_time(grid)} microseconds")
    

    if PRINT_GRID:
        print("\nBefore:")
        print("\n".join(lines))
        print("\nAfter:")
        print(to_symbols(grid, remaining))