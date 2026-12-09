from pathlib import Path

DATA = Path(__file__).parent / "data"

# Read the three values, e.g. "Seed: bvdhtkmq"
values = {}
for line in DATA.read_text().splitlines():
    if line.strip():
        key, value = line.split(":", 1)
        values[key.strip().lower()] = value.strip()

seed = values["seed"]
password_start = int(values["password start"])
password_length = int(values["password length"])
#act_password_start = password_start + 100000000000000

# Extend the seed until it is long enough to contain the password
s = seed
N = 1

while len(s) < password_start + password_length:
    piece = s[(N - 1):(2 * N - 1)]      # the letters starting from the Nth letter
    s += piece[::-1]                    # reversed, onto the end
    N += 1
print("Part 1 password is: ", s[(password_start-1):(password_start+password_length-1)])

#while len(s) < act_password_start +password_length:
#    piece = s[(N - 1):(2 * N - 1)]      # the letters starting from the Nth letter
#    s += piece[::-1]                    # reversed, onto the end
#    N += 1
#print("Part 2 password is: ", s[(act_password_start-1):(act_password_start+password_length-1)])