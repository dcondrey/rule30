#!/usr/bin/env python3
"""Driver: exact M(n) via the C branch-and-bound ./bnb.

For each n, finds k with count(mass<=k-1)=0 and count(mass<=k)>0, so M(n)=k
and the count at k is the number of minimizers. Appends JSON lines.
Usage: run_bnb.py n_start n_end out.jsonl [timeout_s]
"""
import json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent

def run(n, k, timeout):
    t0 = time.time()
    out = subprocess.run([str(HERE / "bnb"), str(n), str(k)], capture_output=True,
                         text=True, timeout=timeout, check=True).stdout.split()
    return int(out[2]), int(out[3]), out[4], time.time() - t0

def main():
    n0, n1, outp = int(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    timeout = float(sys.argv[4]) if len(sys.argv) > 4 else 3600
    done = {}
    if outp.exists():
        for line in outp.read_text().splitlines():
            r = json.loads(line); done[r["n"]] = r
    prevM = max([r["M"] for r in done.values()] + [3])
    for n in range(n0, n1 + 1, 4):
        if n in done:
            prevM = done[n]["M"]; continue
        k = max(1, prevM - 3)
        runs = []
        c, nodes, ex, dt = run(n, k, timeout); runs.append((k, c, nodes, dt))
        while c > 0 and k > 1:
            k -= 1
            c, nodes, ex, dt = run(n, k, timeout); runs.append((k, c, nodes, dt))
        while c == 0:
            k += 1
            c, nodes, ex, dt = run(n, k, timeout); runs.append((k, c, nodes, dt))
        # M = k: count(k)>0, count(k-1)=0 recorded in runs
        assert any(r[0] == k - 1 and r[1] == 0 for r in runs) or k == 1
        rec = {"n": n, "M": k, "minimizers": c, "example_depth_order": ex,
               "runs": [{"k": a, "count_mass_le_k": b, "nodes": d, "seconds": round(e, 3)}
                        for a, b, d, e in runs]}
        with outp.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(n, k, c, [(r[0], r[1], r[2], round(r[3], 1)) for r in runs], flush=True)
        prevM = k

if __name__ == "__main__":
    main()
