from collections import Counter
from pathlib import Path

# resolve 'data' relative to this script, so it works from any working directory
DATA = Path(__file__).parent / "data"

with open(DATA) as f:
    arr = [int(x) for x in f.read().split()]


counts = Counter(arr)                 # builds the value -> count dict in one call
top3 = counts.most_common()[-3:]          # same shape: [(id, count), ...] highest first

final = top3[0][0] * top3[1][0] * top3[2][0]
print(top3)
print(final)