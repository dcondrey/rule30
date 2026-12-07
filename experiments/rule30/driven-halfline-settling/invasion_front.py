"""Does a periodic wall determine a growing prefix of the half-line?

r30-constant-wall-uniform-checkerboard-invasion proves that a constant-one wall
captures the first 2k cells permanently as (01)^k for t >= 9k, so the determined
region advances at lower speed 2/9, and records that the result cannot be
concatenated across arbitrary wall phases.  This measures the same quantity for a
periodic wall: for each time t, the largest k such that cells 1..k agree across
every seed of width at most W.  A k growing linearly in t is an invasion front and
makes a finite capture induction possible; a k that stalls rules it out.
"""
from __future__ import annotations
import argparse, json, time
from halfline import step


def determined_prefix(ww, rule, W, T, seeds=None):
    p = len(ww)
    mask = (1 << (T + W + 2)) - 1
    pool = list(range(1 << W)) if seeds is None else list(seeds)
    states = pool[:]
    out = []
    for t in range(T):
        # longest common low-bit prefix across all states
        x = states[0]
        agree = ~0
        for s in states[1:]:
            agree &= ~(x ^ s)
        k = 0
        while (agree >> k) & 1:
            k += 1
        out.append(k)
        c = ww[t % p]
        states = [step(s, c, rule, mask) for s in states]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", default="0111,0011,0001,1111")
    ap.add_argument("--rule", type=int, default=30)
    ap.add_argument("-W", type=int, default=10)
    ap.add_argument("-T", type=int, default=600)
    ap.add_argument("--json", default="invasion-front.json")
    a = ap.parse_args()
    rows = []
    t0 = time.time()
    for w in a.words.split(","):
        ww = tuple(int(c) for c in w)
        k = determined_prefix(ww, a.rule, a.W, a.T)
        samples = {str(t): k[t] for t in range(0, a.T, max(1, a.T // 12))}
        # least-squares slope over the second half, as a front speed
        half = a.T // 2
        n = a.T - half
        sx = sum(range(half, a.T)); sy = sum(k[half:])
        sxx = sum(t * t for t in range(half, a.T))
        sxy = sum(t * k[t] for t in range(half, a.T))
        slope = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        rows.append({"w": w, "W": a.W, "T": a.T, "k_final": k[-1],
                     "k_max": max(k), "slope_second_half": round(slope, 5),
                     "samples": samples})
        print(f"w={w}: determined prefix k(T)={k[-1]:4d} max {max(k):4d} "
              f"front speed {slope:+.4f}   k at t=0,T/4,T/2,3T/4,T: "
              f"{k[0]},{k[a.T//4]},{k[half]},{k[3*a.T//4]},{k[-1]}"
              f"  [{time.time()-t0:.0f}s]", flush=True)
    json.dump({"rule": a.rule, "rows": rows}, open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
