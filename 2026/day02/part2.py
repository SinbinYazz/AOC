from pathlib import Path
from collections import Counter

DATA = Path(__file__).parent / "data"

with open(DATA) as f:
    # f.read() gets the whole file as one string,
    # .strip() removes any potential newlines at end of file
    arr = list(f.read().strip())

def getTravel(begin, end):
    if begin > end:
        travel = (end + 6) - begin
    elif begin < end:
        travel = end - begin
    return(travel)

values = {"r": 1, "o": 2, "y": 3, "g": 4, "b": 5, "v":6}
# starting point is r...optimal path will always be to do all r's, then max move to v if available, then -> b -> g -> y -> o
order = ["v", "b", "g", "y", "o"]

counts = Counter(arr)

current = 1
distance = counts["r"] * 6

for letter in order:
    n = counts[letter]
    if n > 0:
        distance += getTravel(current, values[letter])
        current = values[letter]
        n -= 1
    distance += n * 6

print(counts)
print(distance)

