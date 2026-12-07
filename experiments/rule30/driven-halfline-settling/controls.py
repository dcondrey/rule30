"""V1/V2 harness controls.  Exit 1 on any failure."""
from __future__ import annotations
import sys
from halfline import run_halfline, lone_seed_cols, RULES

FAIL = []


def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{(' : ' + detail) if detail else ''}")
    if not ok:
        FAIL.append(name)


def main():
    T = 3000
    for rule in RULES:
        tr = lone_seed_cols(T, rule, 4)
        got = run_halfline(lambda t, tr=tr: tr[0][t], T, rule, 3)
        check(f"V1 rule {rule}: driven half-line reproduces singleton cols 1,2,3",
              got == tr[1:])
    for rule in (90, 210):
        c = lone_seed_cols(2000, rule, 1)[0]
        tail = set(c[1000:])
        check(f"V2 rule {rule}: singleton centre eventually constant",
              len(tail) == 1, f"tail value {tail}")
    c30 = lone_seed_cols(2000, 30, 1)[0]
    check("V2 rule 30: singleton centre not eventually constant in [1000,2000)",
          len(set(c30[1000:])) == 2)
    T2 = 1 << 14
    rho = run_halfline(lambda t: 1 if t == 0 else 0, T2, 210, 1)[0]
    want = [1 if t >= 1 and (t + 1) & t == 0 else 0 for t in range(T2)]
    check("V2 rule 210: RHP(empty, 1 0^inf) column 1 is [t = 2^k - 1, k >= 1]",
          rho == want,
          f"ones at {[t for t in range(min(T2, 64)) if rho[t]]}")
    rho90 = run_halfline(lambda t: 1 if t == 0 else 0, T2, 90, 1)[0]
    check("V2 rule 90: same drive gives the same column 1 as rule 210",
          rho90 == rho)
    print("FAILURES:", FAIL if FAIL else "none")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
