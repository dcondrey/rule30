"""Finite-case checker for Theorem B of RESULTS-general-theorems-linear-mirror-and-moving-observers.md.

Theorem B: for a local rule f on {0,1} with f(0,0,0) = 0, f(0,0,1) = 1 and f left-permutive, every nonzero
left-finite row, every offset h and every rational speed p/q with -q < p < q, the traces
x_(h+floor(pt/q))(t) and x_(h+floor(pt/q)+1)(t) are not both eventually periodic. The hypotheses select
exactly the elementary rules 30, 90, 150 and 210 (enumerated here).

Finite consistency check: for each rule in the class, each listed seed, each reduced speed p/q with q <= 4
and each offset h in [-3, 3], the two traces are computed to a horizon H and it is confirmed that there is no
period P <= PMAX with both traces P-periodic from onset T0. A pair periodic from any earlier onset would also
be periodic from T0, so one comparison per P suffices. Integer paths with other periodic increment patterns
(the theorem's general form) are included. Controls that must come out periodic: speeds -1 and +1 for Rule
30 (the excluded boundary speeds, where the pairs are 11 and 10 forever), Rule 254 at speed 0 (quiescent and
left-spreading but not left-permutive; every column is eventually 1) and Rule 60 at speed 0 (quiescent and
left-permutive but f(0,0,1) = 0; columns 0 and 1 of the lone seed have periods 1 and 2).

Usage: uv run --offline --no-project python moving_observers_check.py [H] [T0] [PMAX]
Writes moving_observers_check.json beside the script.
"""
import json
import math
import os
import sys
import time

H = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
T0 = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
PMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 64
HERE = os.path.dirname(os.path.abspath(__file__))


def rule_fn(n):
    return lambda a, b, c: (n >> (4 * a + 2 * b + c)) & 1


def class_rules():
    out = []
    for n in range(256):
        f = rule_fn(n)
        quiescent = f(0, 0, 0) == 0
        spreading = f(0, 0, 1) == 1
        permutive = all(f(0, b, c) != f(1, b, c) for b in (0, 1) for c in (0, 1))
        if quiescent and spreading and permutive:
            out.append(n)
    return out


def evolve(n, seed, H):
    """Rows as ints; cell j at time t sits at bit j - lo + t (the row is re-based one site left per step).
    Returns (rows, lo)."""
    f = rule_fn(n)
    table = [f((m >> 2) & 1, (m >> 1) & 1, m & 1) for m in range(8)]
    lo = min(seed)
    x = 0
    for j, v in seed.items():
        if v:
            x |= 1 << (j - lo)
    rows = [x]
    for t in range(H):
        # new bit b' = f(old b'-2, old b'-1, old b')
        a_, b_, c_ = x << 2, x << 1, x
        y = 0
        for m in range(1, 8):
            if table[m]:
                aa = a_ if m & 4 else ~a_
                bb = b_ if m & 2 else ~b_
                cc = c_ if m & 1 else ~c_
                y |= aa & bb & cc
        width = (x.bit_length() + 2)
        y &= (1 << width) - 1
        x = y
        rows.append(x)
    return rows, lo


def trace(rows, lo, path):
    acc = 0
    for t, j in enumerate(path):
        bit = j - lo + t
        if bit >= 0 and (rows[t] >> bit) & 1:
            acc |= 1 << t
    return acc


def common_periods(tr1, tr2, H, T0, PMAX):
    found = []
    for P in range(1, PMAX + 1):
        n = H + 1 - T0 - P
        mask = (1 << n) - 1
        if (((tr1 >> T0) ^ (tr1 >> (T0 + P))) & mask) == 0 and (((tr2 >> T0) ^ (tr2 >> (T0 + P))) & mask) == 0:
            found.append(P)
    return found


def floor_path(h, p, q, H):
    return [h + (p * t) // q for t in range(H + 1)]


def increment_path(h, pattern, H):
    out = [h]
    for t in range(H):
        out.append(out[-1] + pattern[t % len(pattern)])
    return out


def speeds(qmax):
    out = []
    for q in range(1, qmax + 1):
        for p in range(-q + 1, q):
            if math.gcd(abs(p), q) == 1 or p == 0 and q == 1:
                out.append((p, q))
    return out


SEEDS = {"lone": {0: 1}, "11": {0: 1, 1: 1}, "101": {0: 1, 2: 1}, "1101": {0: 1, 1: 1, 3: 1},
         "10011": {-2: 1, 1: 1, 2: 1}}
PATTERNS = {"1,1,0,-1": [1, 1, 0, -1], "1,1,1,0,0,0,-1": [1, 1, 1, 0, 0, 0, -1], "-1,-1,-1,1": [-1, -1, -1, 1],
            "0,1,1,0,-1,0": [0, 1, 1, 0, -1, 0], "1,1,1,1,-1,0,0,0": [1, 1, 1, 1, -1, 0, 0, 0]}

if __name__ == "__main__":
    t_start = time.time()
    rules = class_rules()
    print("rules with f(000)=0, f(001)=1, left-permutive:", rules, flush=True)
    assert rules == [30, 90, 150, 210]
    receipt = dict(H=H, T0=T0, PMAX=PMAX, class_rules=rules, speeds=speeds(4), checks={}, controls={})
    for n in rules:
        for sname, seed in (SEEDS.items() if n == 30 else [("lone", SEEDS["lone"])]):
            rows, lo = evolve(n, seed, H)
            pairs = violations = 0
            per_speed = {}
            for p, q in speeds(4):
                for h in range(-3, 4):
                    path = floor_path(h, p, q, H)
                    cp = common_periods(trace(rows, lo, path), trace(rows, lo, [j + 1 for j in path]), H, T0, PMAX)
                    pairs += 1
                    if cp:
                        violations += 1
                        per_speed[f"{p}/{q},h={h}"] = cp[:3]
            for pname, pattern in PATTERNS.items():
                for h in range(-2, 3):
                    path = increment_path(h, pattern, H)
                    cp = common_periods(trace(rows, lo, path), trace(rows, lo, [j + 1 for j in path]), H, T0, PMAX)
                    pairs += 1
                    if cp:
                        violations += 1
                        per_speed[f"pattern {pname},h={h}"] = cp[:3]
            receipt["checks"][f"rule{n}/{sname}"] = dict(pairs=pairs, periodic_pairs=violations, detail=per_speed)
            print(f"rule {n} seed {sname}: {pairs} observer pairs, {violations} periodic pairs", flush=True)
            assert violations == 0
    # controls (must be periodic)
    rows, lo = evolve(30, SEEDS["lone"], H)
    ctrl = {}
    ctrl["rule30 speed -1 left edge (h=0: path -t)"] = common_periods(trace(rows, lo, floor_path(0, -1, 1, H)),
                                                                     trace(rows, lo, floor_path(1, -1, 1, H)), H, T0, PMAX)[:3]
    ctrl["rule30 speed +1 right edge (path t)"] = common_periods(trace(rows, lo, floor_path(0, 1, 1, H)),
                                                                trace(rows, lo, floor_path(1, 1, 1, H)), H, T0, PMAX)[:3]
    for n in (254, 60):
        r2, lo2 = evolve(n, SEEDS["lone"], H)
        ctrl[f"rule{n} speed 0"] = common_periods(trace(r2, lo2, floor_path(0, 0, 1, H)),
                                                  trace(r2, lo2, floor_path(1, 0, 1, H)), H, T0, PMAX)[:3]
    # Rule 90's own centre is periodic (period 1 from t=1) while its pairs are not: the single-trace control
    r90, lo90 = evolve(90, SEEDS["lone"], H)
    c90 = trace(r90, lo90, floor_path(0, 0, 1, H))
    ctrl["rule90 centre alone"] = common_periods(c90, c90, H, T0, PMAX)[:3]
    receipt["controls"] = ctrl
    print("controls:", ctrl, flush=True)
    assert all(ctrl.values())
    receipt["seconds"] = round(time.time() - t_start, 1)
    with open(os.path.join(HERE, "moving_observers_check.json"), "w") as fh:
        json.dump(receipt, fh, indent=1)
    print("all checks passed in", receipt["seconds"], "s")
