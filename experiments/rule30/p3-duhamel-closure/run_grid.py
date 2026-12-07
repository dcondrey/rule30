"""Run the demand-set evaluator over the preregistered grid; write grid.jsonl.

Build first: cc -O2 -o duhamel_demand duhamel_demand.c

Independent check: Rule 30 centre bits from a big-integer simulation are
compared with cn_eval for every Rule 30 row; Rule 90 and Rule 210 centre is
0 for n > 0 (Frobenius argument, barrier doc section 4) and is checked too.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXE = str(HERE / "duhamel_demand")

def rule30_centre_bigint(nmax):
    # row as integer, bit (i + nmax + 1) holds cell i
    off = nmax + 1
    x = 1 << off
    out = []
    for t in range(nmax + 1):
        out.append((x >> off) & 1)
        left = x << 1   # cell i takes left neighbour i-1: bit of i-1 moves up
        right = x >> 1
        x = left ^ (x | right)
    return out

def main():
    big = [256, 511, 512, 1000, 1023, 1024, 2047, 2048, 3000, 4095, 4096, 6000, 8191, 8192]
    small = [128, 255, 256, 384, 511, 512]
    jobs = []
    srcrules = [("150", "and", "rule30"), ("90", "andnot", "rule30_k90"), ("90", "and", "rule210")]
    for k, s, name in srcrules:
        for o in "LRZ":
            for p in ("p1", "p2a2", "p2a4", "p4"):
                for n in big:
                    jobs.append((k, s, p, o, n, name))
            for p in ("p0", "p3"):
                for n in small:
                    jobs.append((k, s, p, o, n, name))
            jobs.append((k, s, "p1", o, 16384, name))
        for n in (768, 1023, 1024):
            jobs.append((k, s, "p3", "L", n, name))
    for k, name in (("150", "rule150"), ("90", "rule90")):
        for p in ("p0", "p1", "p2a2", "p2a4", "p3", "p4"):
            for n in big + [16384]:
                jobs.append((k, "none", p, "L", n, name))
    c30 = rule30_centre_bigint(16384)
    def run(j):
        k, s, p, o, n, name = j
        r = subprocess.run([EXE, k, s, p, o, str(n)], capture_output=True, text=True)
        d = dict(kv.split("=") for kv in r.stdout.split())
        d = {a: (int(b) if b.lstrip("-").isdigit() else b) for a, b in d.items()}
        d["rule"] = name
        d["rc"] = r.returncode
        if name.startswith("rule30"):
            d["cn_bigint"] = c30[n]
        elif name in ("rule90", "rule210"):
            d["cn_bigint"] = int(n == 0)
        return d
    out = HERE / "grid.jsonl"
    bad = 0
    with ThreadPoolExecutor(max_workers=2) as ex, out.open("w") as f:
        for d in ex.map(run, jobs):
            ok = d["rc"] == 0 and ("cn_bigint" not in d or d["cn_bigint"] == d["cn_eval"])
            bad += not ok
            d["ok"] = ok
            f.write(json.dumps(d) + "\n")
            f.flush()
    print("jobs", len(jobs), "bad", bad)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
