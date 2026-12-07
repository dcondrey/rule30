"""The true near-boundary language by drive phase, against the free-exterior one.

For the drive 0111 the boundary identity x_1(t+1) = c_t XOR (x_1(t) OR x_2(t))
gives, at the phase where c = 1 and the next drive bit is the zero,
    x_1 at the zero time is 0  <=>  x_1 OR x_2 = 1 one step earlier.
So "the Z-trace is eventually 0" is exactly "(x_1, x_2) is not (0, 0) at the phase
before the zero".  This records, per phase, which (x_1..x_k) windows actually occur
at late times over every seed of width at most W, and which the free-exterior
automaton admits, so the gap between them is explicit.
"""
from __future__ import annotations
import argparse, json
from halfline import step
from settling_certificate import cycle_set


def true_language(ww, rule, W, T, k, warmup, sample=0, seed=20260930):
    """Anchored windows by phase.  `sample` draws that many seeds uniformly
    without replacement instead of enumerating all 2^W, so that widths beyond
    about 14 can be reached; the verdict is then over the sample, not over every
    seed of that width."""
    import random as _r
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    states = (list(range(1 << W)) if not sample
              else _r.Random(seed).sample(range(1 << W), sample))
    km = (1 << k) - 1
    seen = [set() for _ in range(p)]
    for t in range(T):
        if t >= warmup:
            ph = t % p
            for s in states:
                seen[ph].add(s & km)
        c = ww[t % p]
        states = [step(s, c, rule, mask) for s in states]
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--word", default="0111")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("-W", type=int, default=12)
    ap.add_argument("-T", type=int, default=1200)
    ap.add_argument("-k", type=int, default=4)
    ap.add_argument("--warmup", type=int, default=600)
    ap.add_argument("--j", type=int, default=10)
    ap.add_argument("--json", default="boundary-language.json")
    a = ap.parse_args()
    ww = tuple(int(c) for c in a.word)
    p = len(ww)
    seen = true_language(ww, a.rule, a.W, a.T, a.k, a.warmup)
    S0, ph0, succ, onset = cycle_set(ww, a.rule, a.j)
    km = (1 << a.k) - 1
    free = [set() for _ in range(p)]
    S = set(S0)
    for step_i in range(p):
        phase = (ph0 + step_i) % p
        free[phase] |= {b & km for b in S}
        c = ww[phase]
        S = {n for b in S for n in succ[c][b]}
    out = {"word": a.word, "rule": a.rule, "W": a.W, "k": a.k,
           "warmup": a.warmup, "j": a.j, "phases": []}
    for phase in range(p):
        t_set = sorted(seen[phase])
        f_set = sorted(free[phase])
        zero_pair_true = [v for v in t_set if (v & 3) == 0]
        zero_pair_free = [v for v in f_set if (v & 3) == 0]
        rec = {"phase": phase, "drive_bit": ww[phase],
               "true_windows": len(t_set), "free_windows": len(f_set),
               "true_with_x1x2_zero": len(zero_pair_true),
               "free_with_x1x2_zero": len(zero_pair_free)}
        out["phases"].append(rec)
        print(f"phase {phase} (drive {ww[phase]}): true windows {len(t_set):3d} "
              f"of {1 << a.k}, free {len(f_set):3d};  (x1,x2)=(0,0) true "
              f"{len(zero_pair_true):3d} free {len(zero_pair_free):3d}")
    json.dump(out, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
