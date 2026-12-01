from pathlib import Path

# resolve 'data' relative to this script, so it works from any working directory
DATA = Path(__file__).parent / "data"

# read the file: 'with' closes it automatically when the block ends
with open(DATA) as f:
    # f.read() gets the whole file as one string,
    # .split() with no argument splits on any whitespace (including newlines)
    # int(x) converts each string to an int; this is a list comprehension
    arr = [int(x) for x in f.read().split()]

def sort_pairs(ids, values):
    paired = sorted(zip(ids, values), key=lambda p: p[1], reverse=True)
    ids[:], values[:] = zip(*paired)

entries = list(set(arr))

TopIds = [0, 0, 0]
TopValues = [0, 0, 0]

for x in entries:
    count = arr.count(x)

    if count > TopValues[0]:
        TopIds[2] = x
        TopValues[2] = count
        sort_pairs(TopIds, TopValues)
    elif count > TopValues[1]:
        TopIds[2] = x
        TopValues[2] = count
        sort_pairs(TopIds, TopValues)
    elif count > TopValues[2]:
        TopIds[2] = x
        TopValues[2] = count
            

final = TopIds[0] * TopIds[1] * TopIds[2]
print(TopIds)
print(TopValues)
print(final)

# ---------------------------------------------------------------
# REFERENCE: counting with a dictionary (single pass, no set() needed)
# ---------------------------------------------------------------

# --- Version A: manual dictionary ---
# counts = {}                          # empty dict, like {} in JS
#
# for x in arr:
#     counts[x] = counts.get(x, 0) + 1
#     # .get(key, default) returns the default if the key is missing,
#     # so first time we see x it's 0 + 1, afterwards it increments
#
# # counts.items() yields (key, value) tuples: (id, count)
# # sort them by count (p[1]), highest first, and slice the first 3
# top3 = sorted(counts.items(), key=lambda p: p[1], reverse=True)[:3]
#
# # top3 looks like [(id, count), (id, count), (id, count)]
# final = top3[0][0] * top3[1][0] * top3[2][0]
# print(top3)
# print(final)


# --- Version B: collections.Counter (does the counting for you) ---
# from collections import Counter       # imports go at the top of the file
#
# counts = Counter(arr)                 # builds the value -> count dict in one call
# top3 = counts.most_common(3)          # same shape: [(id, count), ...] highest first
#
# final = top3[0][0] * top3[1][0] * top3[2][0]
# print(top3)
# print(final)


# --- Syntax notes ---
# [:3]            slice: first 3 items of a list (end index is exclusive)
# top3[0][0]      first tuple's first element (the id); [0][1] would be its count
# ids = [t[0] for t in top3]    list comprehension to pull out just the ids
# a, b, c = top3                destructuring, each of a/b/c is an (id, count) tuple