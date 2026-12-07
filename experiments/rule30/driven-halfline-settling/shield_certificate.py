"""C5: robust shield certificate -- column 1 forced for EVERY infinite right row.

Track the first j cells of the half-line and let the cell just beyond them be
chosen adversarially at every step.  Writing b for (x_1..x_j) and e for the
adversarial cell x_(j+1), one step of the drive c sends b to
evolve(b + (e,), c) for e in {0, 1}.  The true dynamics of any infinite right
row is one branch of this nondeterministic automaton, so a property that holds
on every reachable b holds for every right row.

Starting from all 2^j prefixes and iterating the periodic drive, the reachable
set is eventually periodic in the subset lattice (finitely many subsets).  If on
that eventual cycle every reachable b has the same x_1 at each offset, column 1
is forced from then on for every right row and the trace settles on Z(c) with
period dividing the cycle length.  This is a proof, not a census; failure is
inconclusive, since the adversary is stronger than any single right row.
"""
from __future__ import annotations
import argparse, json, time
from halfline import necklaces, phases

TABLE = {30: lambda p, q, r: p ^ (q | r),
         90: lambda p, q, r: p ^ r,
         210: lambda p, q, r: p ^ ((1 - q) & r)}


def transition(j, rule):
    """succ[c][b] = list of successor prefixes of b under drive bit c."""
    f = TABLE[rule]
    succ = [[None] * (1 << j) for _ in (0, 1)]
    for c in (0, 1):
        for b in range(1 << j):
            outs = []
            for e in (0, 1):
                cells = [(b >> i) & 1 for i in range(j)] + [e]
                nxt = 0
                for i in range(j):
                    left = c if i == 0 else cells[i - 1]
                    v = f(left, cells[i], cells[i + 1])
                    if v:
                        nxt |= 1 << i
                outs.append(nxt)
            succ[c][b] = outs
    return succ


def run(ww, rule, j, maxsteps):
    p = len(ww)
    succ = transition(j, rule)
    S = frozenset(range(1 << j))
    seen = {}
    hist = []
    for t in range(maxsteps):
        key = (S, t % p)
        if key in seen:
            start = seen[key]
            cycle = hist[start:]
            forced = []
            for Sk, _ in cycle:
                vals = {b & 1 for b in Sk}
                forced.append(sorted(vals))
            return {"onset": start, "cycle_len": len(cycle),
                    "forced": all(len(v) == 1 for v in forced),
                    "column1_per_offset": forced if len(forced) <= 64 else None,
                    "cycle_set_sizes": [len(Sk) for Sk, _ in cycle][:64]}
        seen[key] = t
        hist.append((S, t % p))
        c = ww[t % p]
        S = frozenset(n for b in S for n in succ[c][b])
    return {"onset": None, "cycle_len": None, "forced": False}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmin", type=int, default=2)
    ap.add_argument("--pmax", type=int, default=8)
    ap.add_argument("--words", default="")
    ap.add_argument("-j", type=int, default=10)
    ap.add_argument("--maxsteps", type=int, default=4000)
    ap.add_argument("--rules", default="30,210,90")
    ap.add_argument("--json", default="shield-certificate.json")
    a = ap.parse_args()
    if a.words:
        wl = [tuple(int(ch) for ch in x) for x in a.words.split(",")]
    else:
        wl = [pw for p in range(a.pmin, a.pmax + 1)
              for w in necklaces(p) for pw in phases(w)]
    rows = []
    t0 = time.time()
    for rule in [int(x) for x in a.rules.split(",")]:
        for ww in wl:
            r = run(ww, rule, a.j, a.maxsteps)
            r.update(rule=rule, j=a.j, p=len(ww), w="".join(map(str, ww)))
            rows.append(r)
            print(f"rule {rule:3d} w={r['w']:9s} j={a.j} onset={r['onset']} "
                  f"cycle={r['cycle_len']} forced={r['forced']} "
                  f"sizes={r.get('cycle_set_sizes')}  [{time.time()-t0:.0f}s]",
                  flush=True)
    json.dump({"j": a.j, "maxsteps": a.maxsteps, "rows": rows},
              open(a.json, "w"), indent=1)
    print("wrote", a.json)


if __name__ == "__main__":
    main()
