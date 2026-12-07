"""Gate the census against the pre-registered controls and hypothesis H2.

Reads data/census_w*.json, data/blocks_w*.txt and smt_reproduction_w8_p6.json;
prints a report and exits nonzero if any control fails."""
import glob
import json
import re
import sys

fail = 0
cen = {}
for path in glob.glob("data/census_w*.json"):
    d = json.load(open(path))
    cen[d["W"]] = {q["p"]: q for q in d["periods"]}
Ws = sorted(cen)

# Control 1: proved lower bound A(W,p) >= W+1-p for p <= W.
lb_bad = [(W, p) for W in Ws for p in range(1, W + 1) if cen[W][p]["A"] < W + 1 - p]
print("control1 lower-bound violations:", lb_bad)
fail |= bool(lb_bad)

# Control 2: SMT table H(p,w) = A_nonconst + p - 1.
smt = json.load(open("smt_reproduction_w8_p6.json"))
smt_bad, smt_n = [], 0
for rec in smt["rule30_certificates"]:
    w, p, H = rec["support_radius"], rec["proposed_period"], rec["maximum_certified_periodic_horizon"]
    if w not in cen:
        continue
    smt_n += 1
    mine = cen[w][p]["A_nonconst"] + p - 1
    if mine != H or rec["stopped_at_search_horizon"]:
        smt_bad.append((w, p, H, mine))
print(f"control2 SMT cells compared: {smt_n}, mismatches: {smt_bad}")
fail |= bool(smt_bad) or smt_n == 0

# C(W,64,128): no unresolved pair.
unres = [(W, p) for W in Ws for p in cen[W] if cen[W][p]["unresolved"]]
print("C(W,64,128) unresolved pairs:", unres)

# H2: A(W,p) <= 2W+10 for W<=12.
kills = [(W, p, cen[W][p]["A"]) for W in Ws if W <= 12 for p in cen[W] if cen[W][p]["A"] > 2 * W + 10]
print("H2 kills (W<=12):", kills)
print()
print(" W  max_p A   argmax p   max_p A-(2W+1)   A(W,1)  A(W,2)  A(W,3)  mean_p A")
for W in Ws:
    A = {p: cen[W][p]["A"] for p in cen[W]}
    m = max(A.values())
    arg = [p for p in A if A[p] == m]
    print(f"{W:2d}  {m:7d}   {str(arg):9s}  {m-(2*W+1):14d}   {A[1]:6d}  {A[2]:6d}  {A[3]:6d}  {sum(A.values())/len(A):7.2f}")
print()
print("A(W,p) for p=1..64, one row per W:")
for W in Ws:
    print(f"W={W:2d}", " ".join(f"{cen[W][p]['A']:2d}" for p in range(1, 65)))

# Necklace view for p<=12 at the largest W: worst primitive necklaces.
Wm = Ws[-1]
blk = {}
for line in open(f"data/blocks_w{Wm}.txt"):
    p, v, a = map(int, line.split())
    blk[(p, v)] = a
def rot(v, p, k):
    return ((v >> k) | (v << (p - k))) & ((1 << p) - 1)
def primitive(v, p):
    return all(rot(v, p, k) != v for k in range(1, p) if p % k == 0)
print(f"\nper-necklace max a_p at W={Wm} (block = c_0..c_(p-1), bit t = c_t):")
for p in range(2, 13):
    seen, rows = set(), []
    for v in range(1 << p):
        if v in seen or not primitive(v, p):
            continue
        orbit = {rot(v, p, k) for k in range(p)}
        seen |= orbit
        best = max(blk[(p, u)] for u in orbit)
        word = "".join(str(min(orbit) >> t & 1) for t in range(p))
        rows.append((best, word))
    rows.sort(reverse=True)
    print(f"p={p:2d} necklaces={len(rows):3d} worst={rows[:3]} best={rows[-1]}")
sys.exit(1 if fail else 0)
