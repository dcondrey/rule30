"""Controls and (C) analysis over the tape histograms written by tape_census.c.

Usage: uv run --no-project python analyze_tapes.py R_MAX
Reads data/tapes_r{r}.txt for r=1..R_MAX; writes c-census.json and prints the report.
"""
import importlib.util
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from aperiodic_mortality_audit import load_oracle, oracle_step  # noqa: E402


def load(r):
    tapes = {}
    for line in open(HERE / "data" / f"tapes_r{r}.txt"):
        k, c = line.split()
        k = int(k, 16)
        n = k.bit_length() - 1
        tapes[tuple((k >> t) & 1 for t in range(n))] = int(c)
    assert sum(tapes.values()) == 1 << (2 * r - 1)
    return tapes


def repeats(tape):
    return sum(x == y for x, y in zip(tape, tape[1:]))


def prefix_counts(tapes):
    C = defaultdict(int)
    for tape, c in tapes.items():
        for n in range(len(tape) + 1):
            C[tape[:n]] += c
    return C


def oracle_histogram(r, oracle):
    hist = Counter()
    for first in (2, 3):
        for rest in product(range(4), repeat=r - 1):
            word, tape = (first, *rest), []
            while True:
                nxt = oracle_step(word, oracle)
                if nxt is None:
                    break
                word, z = nxt
                tape.append(z)
                if len(tape) > 63:
                    raise RuntimeError("oracle lifetime cap")
            hist[tuple(tape)] += 1
    return dict(hist)


def main():
    r_max = int(sys.argv[1])
    oracle = load_oracle()
    report = {"controls": {}, "per_r": {}}

    for r in range(1, min(r_max, 7) + 1):
        assert oracle_histogram(r, oracle) == load(r), f"oracle mismatch at r={r}"
    report["controls"]["oracle_histogram_r1_7"] = "equal"

    C3, C6 = prefix_counts(load(3)), prefix_counts(load(6))
    report["controls"]["C3"] = [C3[(0,)], C3[(0, 0)]]
    report["controls"]["C6"] = [C6[(1, 0, 1)], C6[(1, 0, 1, 1)], C6[(1, 0, 1, 1, 1)]]
    assert report["controls"]["C3"] == [8, 8] and report["controls"]["C6"] == [36, 36, 36]

    for r in range(1, r_max + 1):
        tapes = load(r)
        C = prefix_counts(tapes)
        full = 2 * r - 1
        best = max(((c << repeats(a), a) for a, c in C.items() if a), default=(0, ()))
        unc = [(full - math.log2(c) - repeats(a), a, c) for a, c in C.items()
               if repeats(a) >= 7]
        margin = min(unc, default=None)
        viol = [(a, c) for a, c in C.items() if (c << repeats(a)) > (1 << full)]
        pow3 = [(a, c) for a, c in C.items() if c * 3 ** repeats(a) > (1 << full)]
        slack_by_D = {}
        for a, c in C.items():
            d = repeats(a)
            s = full - math.log2(c) - d
            if d not in slack_by_D or s < slack_by_D[d][0]:
                slack_by_D[d] = (s, a, c)
        B = max(repeats(t) for t in tapes)
        Nmax = max(len(t) for t in tapes)
        report["per_r"][r] = dict(
            starts=1 << full, distinct_tapes=len(tapes), B=B, N_max=Nmax,
            B_tapes=sorted("".join(map(str, t)) for t in tapes if repeats(t) == B),
            N_max_tapes=sorted("".join(map(str, t)) for t in tapes if len(t) == Nmax),
            W=best[0], W_tape="".join(map(str, best[1])),
            C_violations=[("".join(map(str, a)), c) for a, c in viol],
            sharp_violations=sorted("".join(map(str, t)) for t in tapes if repeats(t) >= r),
            pow3_violations=len(pow3),
            margin_D_ge_7=None if margin is None else dict(
                bits=round(margin[0], 4), tape="".join(map(str, margin[1])), count=margin[2]),
            slack_by_D={d: dict(bits=round(s, 4), tape="".join(map(str, a)), count=c)
                        for d, (s, a, c) in sorted(slack_by_D.items())},
        )
        if r == 14:
            report["controls"]["C14_00001111"] = C[(0, 0, 0, 0, 1, 1, 1, 1)]
            report["controls"]["pow3_detected_r14"] = len(pow3) > 0
    per = report["per_r"]
    if r_max >= 12:
        assert [per[r]["W"] for r in (10, 11, 12)] == [131072, 525312, 2097152]
        assert [per[r]["B"] for r in range(1, 11)] == [0, 0, 1, 1, 2, 3, 4, 3, 6, 7]
        report["controls"]["W10_12_and_B1_10"] = "equal"
    assert r_max < 14 or report["controls"]["pow3_detected_r14"]
    json.dump(report, open(HERE / "c-census.json", "w"), indent=1)

    print("controls:", json.dumps(report["controls"]))
    print(f"{'r':>3} {'starts':>14} {'tapes':>6} {'B':>3} {'Nmax':>4} {'W':>16} {'(C) viol':>8} {'D>=r':>5} {'3^D viol':>8} {'margin D>=7':>12}")
    for r, x in report["per_r"].items():
        m = x["margin_D_ge_7"]
        print(f"{r:>3} {x['starts']:>14} {x['distinct_tapes']:>6} {x['B']:>3} {x['N_max']:>4} {x['W']:>16} "
              f"{len(x['C_violations']):>8} {len(x['sharp_violations']):>5} {x['pow3_violations']:>8} "
              f"{'-' if m is None else m['bits']:>12}")


if __name__ == "__main__":
    main()
