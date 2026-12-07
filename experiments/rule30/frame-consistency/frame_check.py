"""Frame recurrence and depth-table check for the left light-cone frame.

Rows are Python integers; bit i of a row holds cell x = i - OFF. Rule 30 is
x' = p XOR (q OR r); Rule 210 is x' = p XOR (NOT q AND r). Writes frame_check.json.
"""
import json
import sys
import time

T = 3000
DMAX = 420
OFF = T + 2  # cell x lives at bit x + OFF


def step(row, rule):
    mask = (1 << (2 * OFF + 4)) - 1
    p = (row << 1) & mask  # left neighbour
    r = row >> 1  # right neighbour
    q = row
    if rule == 30:
        return p ^ (q | r)
    if rule == 210:
        return p ^ (~q & r) & mask
    if rule == 90:
        return p ^ r
    raise ValueError(rule)


def cell(row, x):
    return (row >> (x + OFF)) & 1


def diagram(seed_bits, rule):
    row = 0
    for i, b in enumerate(seed_bits):
        if b:
            row |= 1 << (i + OFF)
    rows = [row]
    for _ in range(T):
        row = step(row, rule)
        rows.append(row)
    return rows


def frame(rows, dmax):
    """L[j][t] = s(t, -t + j) for 0 <= j <= dmax, 0 <= t <= T."""
    return [[cell(rows[t], -t + j) for t in range(len(rows))] for j in range(dmax + 1)]


def recurrence_ok(L, rule):
    bad = 0
    for j in range(len(L)):
        for t in range(1, len(L[j])):
            a = L[j - 2][t - 1] if j >= 2 else 0
            b = L[j - 1][t - 1] if j >= 1 else 0
            x = L[j][t - 1]
            if rule == 30:
                pred = a ^ (b | x)
            elif rule == 210:
                pred = a ^ ((1 - b) & x)
            else:
                pred = a ^ x
            if pred != L[j][t]:
                bad += 1
    return bad


def eventual_period(seq, tail_from, gmax=64):
    """Smallest g <= gmax with seq[t+g] == seq[t] for all t in [tail_from, len-g)."""
    n = len(seq)
    for g in range(1, gmax + 1):
        if all(seq[t + g] == seq[t] for t in range(tail_from, n - g)):
            return g
    return None


def depth_tables(L, tail_from):
    periods = [eventual_period(Lj, tail_from) for Lj in L]
    first_j = {}
    largest_d = {}
    for g in (2, 4, 8, 16, 32):
        fj = next((j for j, p in enumerate(periods) if p == g), None)
        first_j[g] = fj
        d = -1
        for j, p in enumerate(periods):
            if p is None or g % p != 0:
                break
            d = j
        largest_d[g] = d if d < len(periods) - 1 else f">={d}"
    return periods, first_j, largest_d


def run(name, seed, rule):
    rows = diagram(seed, rule)
    L = frame(rows, DMAX)
    bad = recurrence_ok(L, rule)
    periods, first_j, largest_d = depth_tables(L, tail_from=T // 2)
    return {
        "seed": name,
        "rule": rule,
        "recurrence_violations": bad,
        "centre_first_40": "".join(str(cell(rows[t], 0)) for t in range(40)),
        "eventual_periods_j0_40": periods[:41],
        "first_depth_with_eventual_minimal_period": {str(g): v for g, v in first_j.items()},
        "largest_depth_all_periods_divide": {str(g): v for g, v in largest_d.items()},
    }


def main():
    t0 = time.time()
    cases = [
        ("1", [1], 30),
        ("11", [1, 1], 30),
        ("101", [1, 0, 1], 30),
        ("1001", [1, 0, 0, 1], 30),
        ("10001", [1, 0, 0, 0, 1], 30),
        ("1_0^7_1", [1, 0, 0, 0, 0, 0, 0, 0, 1], 30),
        ("1", [1], 210),
        ("1", [1], 90),
    ]
    out = {"T": T, "DMAX": DMAX, "tail_from": T // 2, "cases": [run(*c) for c in cases]}
    out["wall_seconds"] = round(time.time() - t0, 2)
    json.dump(out, open("frame_check.json", "w"), indent=1)
    for c in out["cases"]:
        print(c["seed"], c["rule"], "viol", c["recurrence_violations"],
              "first", c["first_depth_with_eventual_minimal_period"],
              "largest", c["largest_depth_all_periods_divide"])
    print("wall", out["wall_seconds"])


if __name__ == "__main__":
    sys.exit(main())
