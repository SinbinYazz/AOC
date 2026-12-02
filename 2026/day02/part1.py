from pathlib import Path

DATA = Path(__file__).parent / "data"

with open(DATA) as f:
    # f.read() gets the whole file as one string,
    # .strip() removes any potential newlines at end of file
    arr = list(f.read().strip())

values = {"r": 1, "o": 2, "y": 3, "g": 4, "b": 5, "v":6}

current = 1
next = None
distance = 0

for x in arr:
    n = values[x]
    print (current, x, n, distance)
    if current == n:
        distance += 6
    elif current > n:
        distance = distance + (n + 6) - current
    elif current < n:
        distance = distance + n - current

    current = n
    print(distance)




