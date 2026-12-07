#!/usr/bin/env python3
"""All-time closed-prefix classification of full coherence for sparse seeds.

For a seed (depths of initial ones; depth 0 = rightmost one) and width W, the
right-front prefix through depth W-1 is a closed permutation system. ./prefix_orbit
returns its period and the survivor set S_W of phases t = 1 mod 4 at which all even
depths j < W match the coherence target. If S_W is empty, every n = 1 mod 4 with
n >= W fails full coherence at all times; n < W are checked directly here.

Reductions (proved in RESULTS.md): coherence at n >= 5 forces depths 0 and 2 to be
ones; the seed 101 closes at width 15, so any seed agreeing with 101 through depth 14
fails at every n >= 15. Hence mass-3 seeds reduce to {0,2,d}, d in {1,3..14}; mass-4
seeds reduce to {0,2,d1,d2} with d1 in that list and d1 < d2 < W(d1), where W(d1) is
the closing width of {0,2,d1} (d2 >= W(d1) agrees with {0,2,d1} through depth W(d1)-1).
Usage: closed_prefix.py out.jsonl [--mass4] [--wmax 62] [--timeout 120]
"""
import argparse, json, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent

def direct_coherent(seed, n):
    off = n + 20
    row = sum(1 << (off - d) for d in seed)
    for _ in range(n):
        row = (row << 1) ^ (row | (row >> 1))
    return all(((row >> (off + i)) & 1) == (i % 4 == 1) for i in range(1, n + 1, 2))

def close(seed, wmax, timeout, log=None):
    lines = None
    if log and (HERE / log).exists():
        lines = (HERE / log).read_text().split("\n")
    else:
        try:
            out = subprocess.run([str(HERE / "prefix_orbit"), "3", str(wmax)] + [str(d) for d in sorted(seed)],
                                 capture_output=True, text=True, timeout=timeout).stdout
        except subprocess.TimeoutExpired as e:
            out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        lines = out.split("\n")
    rows = [list(map(int, l.split())) for l in lines if l.strip()]
    last = rows[-1]
    rec = {"seed": sorted(seed)}
    if last[2] == 0:
        W = last[0]
        rec.update(closing_width=W, period_lcm4=last[1],
                   coherent_times=[n for n in range(1, W, 4) if direct_coherent(seed, n)])
    else:
        rec.update(closing_width=None, max_width=last[0], period_lcm4=last[1],
                   survivors=last[3:], survivor_count=last[2],
                   coherent_times_below_width=[n for n in range(1, last[0], 4) if direct_coherent(seed, n)])
    return rec

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--mass4", action="store_true")
    ap.add_argument("--wmax", type=int, default=62); ap.add_argument("--timeout", type=float, default=120)
    a = ap.parse_args()
    recs = []
    with open(HERE / a.out, "w") as f:
        seeds = [{0, 2}] + [{0, 2, d} for d in [1] + list(range(3, 15))]
        for s in seeds:
            log = "prefix-orbit-d6.txt" if s == {0, 2, 6} else None
            r = close(s, 127 if log else a.wmax, a.timeout, log)
            if log:
                r["note"] = "widths >= 62 from prefix-orbit-d6.txt (same binary, started at W=62)"
            recs.append(r); f.write(json.dumps(r) + "\n"); f.flush(); print(json.dumps(r)[:200], flush=True)
        if a.mass4:
            for r3 in recs[1:]:
                d1 = r3["seed"][-1] if r3["seed"] != [0, 1, 2] else 1
                if r3["closing_width"] is None:
                    continue
                for d2 in range(d1 + 1, r3["closing_width"]):
                    s = {0, 2, d1, d2}
                    if len(s) < 4:
                        continue
                    r = close(s, a.wmax, a.timeout); r["mass4"] = True
                    f.write(json.dumps(r) + "\n"); f.flush(); print(json.dumps(r)[:200], flush=True)

if __name__ == "__main__":
    main()
