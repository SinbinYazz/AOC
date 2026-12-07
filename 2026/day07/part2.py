import sys
from fractions import Fraction
from pathlib import Path

DATA = Path(__file__).parent / "data"

TARGET = "SHOVEL"
SPOT = "X"                                                      # the point that marks where to dig


class Unsolvable(Exception):
    """A point's location can't be worked out from the clues (callers may try another route)."""


def parse_rules(lines):
    """
    Map each point id to a list of ways its location is described, in file order. Each is one of:
        ("pos", x, y)               'A is at 10606,13707'
        ("ref", other, dx, dy)      'B is +17,-161 from A'
        ("mid", id_a, id_b)         'SHOVEL is between F and C'
    """
    rules = {}
    for line in lines:
        tokens = line.split()
        point = tokens[0]

        if tokens[2] == "at":                                   # X is at x,y
            x, y = tokens[3].split(",")
            rule = ("pos", int(x), int(y))
        elif tokens[2] == "between":                            # X is between P and Q
            rule = ("mid", tokens[3], tokens[5])
        elif tokens[3] == "from":                               # X is +dx,+dy from P
            dx, dy = tokens[2].split(",")
            rule = ("ref", tokens[4], int(dx), int(dy))
        else:
            sys.exit(f"unrecognized instruction: {line!r}")

        rules.setdefault(point, []).append(rule)
    return rules


def solve(rules, target, solved=None):
    """
    Work back from `target`. `stack` holds the chain of points still waiting on others (last in, first out);
    each entry is [point, which rule we are on, whether a cycle caused any of its rules to fail].
    A rule that can't be resolved (undefined id, cycle, or a dead end) sends the point on to its next rule.
    Pass in `solved` from an earlier call to reuse the positions already worked out.
    Raises Unsolvable if every definition of `target` fails.
    """
    if solved is None:
        solved = {}                                             # point id -> (x, y) once known
    dead = set()                                                # points that can never be solved, whatever the chain
    problems = []                                               # why rules failed, reported if the target can't be solved
    stack = [[target, 0, False]]
    on_stack = {target}

    while stack:
        frame = stack[-1]
        point, index = frame[0], frame[1]

        if point in solved:
            stack.pop()
            on_stack.discard(point)
            continue

        options = rules.get(point, [])
        if index >= len(options):
            # every definition of this point has failed
            if not options:
                problems.append(f"{point} has no instruction")
            if not frame[2]:
                dead.add(point)                                 # not caused by the current chain, so it is final
            stack.pop()
            on_stack.discard(point)
            if not stack:
                raise Unsolvable(f"could not determine {target}:\n  " + "\n  ".join(problems))
            stack[-1][1] += 1                                   # parent moves on to its next definition
            stack[-1][2] = stack[-1][2] or frame[2]
            continue

        rule = options[index]
        kind = rule[0]

        if kind == "pos":
            solved[point] = (rule[1], rule[2])
            stack.pop()
            on_stack.discard(point)
            continue

        needs = [rule[1]] if kind == "ref" else [rule[1], rule[2]]
        pushed = False
        failed = False
        for dep in needs:
            if dep in solved:
                continue
            if dep in dead or (dep not in rules):
                problems.append(f"{point} depends on {dep}, which {'has no instruction' if dep not in rules else 'cannot be solved'}")
                failed = True
            elif dep in on_stack:
                problems.append(f"cycle: {point} depends on {dep}, which is already waiting in the chain")
                frame[2] = True
                failed = True
            else:
                stack.append([dep, 0, False])                   # one dependency at a time
                on_stack.add(dep)
                pushed = True
            break
        if failed:
            frame[1] += 1                                       # try this point's next definition
            continue
        if pushed:
            continue

        # every dependency is solved, so this definition can be worked out
        if kind == "ref":
            _, other, dx, dy = rule
            ox, oy = solved[other]
            solved[point] = (ox + dx, oy + dy)
        else:
            _, first, second = rule
            (ax, ay), (bx, by) = solved[first], solved[second]
            if (ax + bx) % 2 or (ay + by) % 2:
                sys.exit(f"midpoint of {first} and {second} for {point} is not a whole number")
            solved[point] = ((ax + bx) // 2, (ay + by) // 2)
        stack.pop()
        on_stack.discard(point)

    return solved


def find_clues(rules, spot, deriving):
    """
    List every clue that mentions `spot` for another point, in file order:
        ("ref", A, dx, dy)   'A is +dx,+dy from spot'
        ("mid", A, MM)       'A is between spot and MM'
    Clues that involve a point in `deriving` (one we are in the middle of working out) are skipped,
    since they would need the very answer we are looking for.
    """
    clues = []
    for point, options in rules.items():
        if point in deriving:
            continue
        for rule in options:
            if rule[0] == "ref" and rule[1] == spot:
                clues.append(("ref", point, rule[2], rule[3]))
            elif rule[0] == "mid" and spot in (rule[1], rule[2]):
                other = rule[2] if rule[1] == spot else rule[1]
                if other not in deriving:
                    clues.append(("mid", point, other))
    return clues


def derive_spot(rules, solved, spot, deriving=frozenset()):
    """
    `spot` has no clue of its own, so work it out from a clue about another point and add that as a rule
    for `spot` (a shift from that other point), then solve `spot` like any other point.
      'A is +dx,+dy from spot'    -> spot is A with the shift reversed
      'A is between spot and MM'  -> spot is as far from A as MM is, on the opposite side,
                                     so spot is A plus the shift from MM to A
    If MM has no clue of its own either, it is derived the same way first (`deriving` tracks which points
    are being worked out so a clue never depends on its own answer).
    If a clue can't be worked out, the next clue that mentions `spot` is tried.
    """
    deriving = deriving | {spot}
    reasons = []
    for clue in find_clues(rules, spot, deriving):
        try:
            if clue[0] == "ref":
                _, point, dx, dy = clue
                solved = solve(rules, point, solved)
                new_rule = ("ref", point, -dx, -dy)
            else:
                _, mid_point, other = clue
                if other not in rules:
                    solved = derive_spot(rules, solved, other, deriving)
                solved = solve(rules, mid_point, solved)
                solved = solve(rules, other, solved)
                (mx, my), (ox, oy) = solved[mid_point], solved[other]
                new_rule = ("ref", mid_point, mx - ox, my - oy)
        except Unsolvable as problem:
            reasons.append(f"clue on {clue[1]}: " + " ".join(str(problem).split()))
            continue

        rules.setdefault(spot, []).append(new_rule)
        return solve(rules, spot, solved)

    if not reasons:
        raise Unsolvable(f"{spot} has no instruction of its own and no usable clue mentions it")
    raise Unsolvable(f"{spot} has no instruction of its own and none of the clues mentioning it could be worked out:\n  "
                     + "\n  ".join(reasons))


def build_equations(rules, solved, tier):
    """
    Turn clues into linear equations over the points we don't know yet. Only each point's definitions up to
    and including number `tier` (0 = first definitions only) are used. Each equation is
    (coefficients {point: number}, [right side for x, right side for y]); x and y never mix.
        'P is at x,y'           P = (x, y)
        'P is +dx,+dy from Q'   P - Q = (dx, dy)
        'M is between P and Q'  P + Q - 2M = 0
    Points already solved are moved to the right side as constants.
    """
    equations = []
    for point, options in rules.items():
        for rule in options[:tier + 1]:
            coeffs = {}
            rhs = [Fraction(0), Fraction(0)]

            def add(var, amount):
                coeffs[var] = coeffs.get(var, Fraction(0)) + Fraction(amount)

            if rule[0] == "pos":
                add(point, 1)
                rhs = [Fraction(rule[1]), Fraction(rule[2])]
            elif rule[0] == "ref":
                _, other, dx, dy = rule
                add(point, 1)
                add(other, -1)
                rhs = [Fraction(dx), Fraction(dy)]
            else:
                _, first, second = rule
                add(first, 1)
                add(second, 1)
                add(point, -2)

            for var in list(coeffs):
                if var in solved:
                    amount = coeffs.pop(var)
                    rhs[0] -= amount * solved[var][0]
                    rhs[1] -= amount * solved[var][1]
            coeffs = {var: amount for var, amount in coeffs.items() if amount != 0}
            if coeffs:
                equations.append((coeffs, rhs))
    return equations


def determine(equations, target):
    """
    Eliminate unknowns from the equations that connect to `target`. Returns the target's (x, y) as exact
    fractions, or None if the equations leave it undetermined (other unknowns still tangled up with it).
    Raises Unsolvable if the equations contradict each other.
    """
    # Only equations connected to the target (through shared unknown points) can matter
    by_point = {}
    for i, (coeffs, _) in enumerate(equations):
        for var in coeffs:
            by_point.setdefault(var, []).append(i)
    if target not in by_point:
        return None
    seen_points, seen_equations, queue = {target}, set(), [target]
    while queue:
        for i in by_point[queue.pop()]:
            if i not in seen_equations:
                seen_equations.add(i)
                for var in equations[i][0]:
                    if var not in seen_points:
                        seen_points.add(var)
                        queue.append(var)

    pivots = {}                                                 # point -> (coefficients, right side), fully reduced
    for i in sorted(seen_equations):
        coeffs, rhs = dict(equations[i][0]), list(equations[i][1])

        for var in list(coeffs):                                # substitute the points we already have a row for
            if var in pivots:
                factor = coeffs.pop(var)
                row_coeffs, row_rhs = pivots[var]
                for v, amount in row_coeffs.items():
                    if v != var:
                        coeffs[v] = coeffs.get(v, 0) - factor * amount
                rhs[0] -= factor * row_rhs[0]
                rhs[1] -= factor * row_rhs[1]
        coeffs = {v: amount for v, amount in coeffs.items() if amount != 0}

        if not coeffs:
            if rhs != [0, 0]:
                raise Unsolvable("the clues contradict each other")
            continue                                            # redundant clue

        pivot = next((v for v in coeffs if v != target), target)  # keep the target for last
        scale = coeffs[pivot]
        coeffs = {v: amount / scale for v, amount in coeffs.items()}
        rhs = [rhs[0] / scale, rhs[1] / scale]

        for other_coeffs, other_rhs in pivots.values():         # take the new pivot out of every earlier row
            if pivot in other_coeffs:
                factor = other_coeffs[pivot]
                for v, amount in coeffs.items():
                    other_coeffs[v] = other_coeffs.get(v, 0) - factor * amount
                    if other_coeffs[v] == 0:
                        del other_coeffs[v]
                other_rhs[0] -= factor * rhs[0]
                other_rhs[1] -= factor * rhs[1]
        pivots[pivot] = (coeffs, rhs)

    if target in pivots and set(pivots[target][0]) == {target}:
        return tuple(pivots[target][1])
    return None


def solve_linear(rules, solved, target):
    """
    For when clues are tangled (A depends on B and B on A): treat every clue as an equation and solve them
    together. Starts with each point's first definition only; if that leaves `target` undetermined, the next
    definitions are added too, and so on.
    """
    tiers = max(len(options) for options in rules.values())
    for tier in range(tiers):
        equations = build_equations(rules, solved, tier)
        result = determine(equations, target)
        if result is not None:
            x, y = result
            if x.denominator != 1 or y.denominator != 1:
                sys.exit(f"{target} works out to {float(x)},{float(y)}, which is not a whole number")
            solved[target] = (int(x), int(y))
            return solved
    raise Unsolvable(f"{target} is not pinned down by the clues, even using every definition")


if __name__ == "__main__":
    lines = [line.strip() for line in DATA.read_text().splitlines() if line.strip()]
    rules = parse_rules(lines)
    try:
        solved = solve(rules, TARGET)
        x, y = solved[TARGET]
        print(f"{TARGET} is at {x},{y}")

        try:
            if SPOT in rules:
                # The spot has its own clue: work it out the same way, reusing everything solved so far
                solved = solve(rules, SPOT, solved)
            else:
                # The spot only appears inside other points' clues (a shift from it, or a midpoint with it)
                solved = derive_spot(rules, solved, SPOT)
        except Unsolvable as first_attempt:
            # Clues that depend on each other in a loop: solve them together as equations
            try:
                solved = solve_linear(rules, solved, SPOT)
            except Unsolvable as second_attempt:
                sys.exit(f"{first_attempt}\n\nsolving the clues together as equations: {second_attempt}")
        x, y = solved[SPOT]
        print(f"{SPOT} is at {x},{y}")
    except Unsolvable as problem:
        sys.exit(str(problem))