from pathlib import Path

DATA = Path(__file__).parent / "data"


length_total = 0

def shortest_pattern(barcode):
    n = len(barcode)
    letters = set(barcode) - {"?"}

    # 0 or 1 real letters: a single repeating letter covers it
    if len(letters) <= 1:
        return 1

    # unique letter count is the minimum possible length
    for length in range(len(letters), n + 1):
        # Slice the barcode into substrings of `length` (final one may be shorter, no padding)
        rows = [barcode[i:i + length] for i in range(0, n, length)]

        # Stack the rows and compare vertically: column c is the c-th char of every row
        ok = True
        for c in range(length):
            column = {row[c] for row in rows if c < len(row)} - {"?"}
            if len(column) > 1:             # two different real letters in one column
                ok = False
                break
        if ok:
            return length
        
    return n  # unreachable (length n always works), kept for safety


#if __name__ == "__main__":
#    with open(DATA) as f:
#        barcodes = [line.strip() for line in f if line.strip()] 
barcodes = DATA.read_text().split()
    
length_total = sum(shortest_pattern(b) for b in barcodes)
print(length_total)
    