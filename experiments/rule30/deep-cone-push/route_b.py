"""Route B of two-sided-pin-sieve Theorem 1 for 000000010111: from the eight forced zero residues, derive column 0,
iterate the left column recursion x_t(j+1) = x_(t+1)(j) XOR (x_t(j) OR x_t(j-1)) over p-periodic columns, and report
the pair cycle and the latest first-one time.  Certificates: residues 0, 6, 8 from ../two-sided-pin-sieve/cones.json,
residues 1-5 from push.jsonl (least forced depth by binary search)."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = "000000010111"
p = len(W)
cones = json.loads((HERE.parent / "two-sided-pin-sieve" / "cones.json").read_text())["words"][W]["residues"][str(p)]
res = {int(r): (d["depth"], d["value"]) for r, d in cones.items() if d}
for line in open(HERE / "push.jsonl"):
    o = json.loads(line)
    if o["word"] == W and "least_forced_depth_found" in o:
        res[o["residue"]] = (o["least_forced_depth_found"], o["value"])
zeros = [r for r in range(p) if W[r] == "0"]
assert sorted(res) == zeros, (sorted(res), zeros)
for r, (T, v) in res.items():
    assert T % p == r
print("certificates", dict(sorted(res.items())))
col0 = [1 ^ int(W[(s + 1) % p]) if W[s] == "1" else int(W[(s + 1) % p]) ^ res[s][1] for s in range(p)]
cm1, c0, seen, j, worst, ok = [int(x) for x in W], col0, {}, 0, 0, True
while (tuple(cm1), tuple(c0)) not in seen:
    seen[(tuple(cm1), tuple(c0))] = j
    c1 = [c0[(t + 1) % p] ^ (c0[t] | cm1[t]) for t in range(p)]
    if 1 not in c1:
        ok = False; print("column without a one at depth", j + 1)
    else:
        worst = max(worst, c1.index(1))
    cm1, c0, j = c0, c1, j + 1
start = seen[(tuple(cm1), tuple(c0))]
print("col0", "".join(map(str, col0)), "cycle start", start, "len", j - start, "max first-one", worst, "<= p-1:", worst <= p - 1)
print("ROUTE_B_OK", ok and worst <= p - 1)
