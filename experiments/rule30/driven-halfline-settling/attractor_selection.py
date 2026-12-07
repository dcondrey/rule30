"""Which attractor does a finite right seed select, and is that a bounded function of it?

Under the drive 0111 every seed of width <= 12 gives a Z-trace that is eventually
constant.  If the eventual value were a function of a bounded window of the seed,
settling for every finite seed would follow from a finite check.  This script
measures whether it is: for each k it asks whether the eventual value is determined
by the low k bits, by the high k bits, or by the popcount parity, and reports the
first k that works.  At 0111 the measured answer is a single attractor, eventual
value 0, for every seed (RESULTS.md section 9; the "one of two attractors" wording
this docstring carried until 2026-10-01 was stale against that result).  The
question is live for 0011 and 0001, which have several attractors.
"""
from __future__ import annotations
import argparse, json
from halfline import step


def eventual_label(ww, rule, R, wbits, T=6000):
    p = len(ww)
    mask = (1 << (T + wbits + 2)) - 1
    S = R
    tail = []
    for t in range(T):
        if ww[t % p] == 0 and t > T // 2:
            tail.append(S & 1)
        S = step(S, ww[t % p], rule, mask)
    vals = set(tail)
    return (tail[0] if len(vals) == 1 else None), len(vals)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--word", default="0111")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("--wbits", type=int, default=12)
    ap.add_argument("--json", default="attractor-selection.json")
    a = ap.parse_args()
    ww = tuple(int(c) for c in a.word)
    N = 1 << a.wbits
    lab, nonconst = {}, 0
    for R in range(N):
        v, nv = eventual_label(ww, a.rule, R, a.wbits)
        if v is None:
            nonconst += 1
        lab[R] = v
    print(f"word {a.word} rule {a.rule}: {N} seeds, "
          f"non-constant tails {nonconst}, "
          f"label counts 0:{sum(1 for v in lab.values() if v == 0)} "
          f"1:{sum(1 for v in lab.values() if v == 1)}")
    res = {"word": a.word, "rule": a.rule, "wbits": a.wbits,
           "non_constant": nonconst,
           "counts": {"0": sum(1 for v in lab.values() if v == 0),
                      "1": sum(1 for v in lab.values() if v == 1)},
           "tests": []}
    present = {v for v in lab.values() if v is not None}
    if nonconst == 0 and len(present) == 1:
        res["tests"].append("constant: one attractor for every seed")
        print(f"  ONE attractor for every seed, eventual value "
              f"{next(iter(present))}; no seed-dependent selection to explain")
        json.dump(res, open(a.json, "w"), indent=1)
        print("wrote", a.json)
        return

    def determined(keyfn, name):
        m = {}
        for R, v in lab.items():
            k = keyfn(R)
            if k in m and m[k] != v:
                return False
            m[k] = v
        res["tests"].append(name)
        return True
    for k in range(1, a.wbits):
        if determined(lambda R, k=k: R & ((1 << k) - 1), f"low {k} bits"):
            print(f"  determined by the LOW {k} bits")
            break
    else:
        print("  not determined by any PROPER low-bit window")
    for k in range(1, a.wbits):
        if determined(lambda R, k=k: R >> (a.wbits - k), f"high {k} bits"):
            print(f"  determined by the HIGH {k} bits")
            break
    else:
        print("  not determined by any PROPER high-bit window")
    if determined(lambda R: bin(R).count("1") & 1, "popcount parity"):
        print("  determined by popcount parity")
    json.dump(res, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
