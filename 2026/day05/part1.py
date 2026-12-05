from pathlib import Path

DATA = Path(__file__).parent / "data"


def append(value, arg):
    if value == 0:
        return int(arg)
    return int(str(value) + arg)

def multiply(value, arg):
    return value * arg

def divide(value, arg):
    return value // arg                      

def replace(value, arg):
    old, new = arg                           
    return int(str(value).replace(old, new))

def octal(value, arg):
    return int(format(value, "o"))          

def bksp(value, arg):
    s = str(value)[:-1]                      
    return int(s) if s else 0


def parse_button(token):
    inner = token.strip("[]")
    if inner == "oct":
        return (octal, None)
    if inner == "bksp":
        return (bksp, None)
    if inner.startswith("*"):
        return (multiply, int(inner[1:]))
    if inner.startswith("/"):
        return (divide, int(inner[1:]))
    if "->" in inner:
        old, new = inner.split("->")
        return (replace, (old, new))
    return (append, inner)                   


def total_of_all_presses(buttons):
    seen = {0}                               
    for act1, arg1 in buttons:               # 1 press
        v1 = act1(0, arg1)
        seen.add(v1)                         
        for act2, arg2 in buttons:           # 2 presses
            v2 = act2(v1, arg2)
            seen.add(v2)
            for act3, arg3 in buttons:       # 3 presses
                v3 = act3(v2, arg3)
                seen.add(v3)
    return sum(seen)



if __name__ == "__main__":
    tokens = DATA.read_text().split()
    buttons = [parse_button(t) for t in tokens]
    print(total_of_all_presses(buttons))
