"""Independent pure-list checks of the block_* claims (no imports from cycle_closure or block_*).

1  The alternating orbit (block_orbit_P8.json columns, extended with spatial period 7 from
   column 2) satisfies the driven rule cell by cell on columns 1..80, times 0..7.
2  C_k = {orbit columns 1..a, then w in Sigma (block_structure.json)} at window a+12, a = 7k+1:
   x_1 = 0 on every member and every block image under every exterior is in C_k, k = 0..12,
   computed on bit lists.
3  Every width-22 miss (block_census_W22.json), the six width-20 misses and seeds 2354, 6450:
   exact plain-list simulation from the seed to t = 2800; k is read from the row (orbit
   agreement), the first t = 0 mod 4 with the (a+12)-prefix in C_k is recorded, and x_1 = 0 is
   checked at every later t = 0 mod 4 up to 2800.
4  Bare orbit prefix at window 40: BFS with parent pointers to a member with x_1 = 1, and the
   exterior word sequence replayed block by block on lists.
Writes block_verify.json; exits 1 on any failure.
"""
import json, sys
from collections import deque
DRIVE = (0, 1, 1, 1)
fails = []
oc = [x[0] for x in json.load(open("block_orbit_P8.json"))["cols_by_depth"]]  # oc[j] = column j+1
def ocol(j):  # column j >= 1, bit t = cell at time t
    i = j - 1
    return oc[i] if i < 8 else oc[1 + (i - 1) % 7]
# 1
c0 = sum(DRIVE[t % 4] << t for t in range(8))
cols = [c0] + [ocol(j) for j in range(1, 82)]
for j in range(1, 81):
    for t in range(8):
        lhs = (cols[j] >> ((t + 1) % 8)) & 1
        rhs = ((cols[j - 1] >> t) & 1) ^ (((cols[j] >> t) & 1) | ((cols[j + 1] >> t) & 1))
        if lhs != rhs: fails.append(("orbit rule", j, t))
orbit_row0 = [(ocol(j) >> 0) & 1 for j in range(1, 200)]  # columns 1..199 at t = 0 (= t = 4)
assert all(((ocol(j) >> 0) & 1) == ((ocol(j) >> 4) & 1) for j in range(1, 80))
# list-based block on a window of L cells plus 4 exterior cells
def block_list(cells, ext):
    w = list(cells) + list(ext)
    for c in DRIVE:
        w = [(c if i == 0 else w[i - 1]) ^ (w[i] | w[i + 1]) for i in range(len(w) - 1)]
    return tuple(w)
EXTS = [tuple((z >> i) & 1 for i in range(4)) for z in range(16)]
Sigma = json.load(open("block_structure.json"))["Sigma_bits"]
def C_k(k):
    a = 7 * k + 1
    return {tuple(orbit_row0[:a]) + tuple(int(ch) for ch in s) for s in Sigma}, a
res2 = []
for k in range(13):
    C, a = C_k(k)
    ok_safe = all(u[0] == 0 for u in C)
    ok_closed = all(block_list(u, e) in C for u in C for e in EXTS)
    res2.append([k, a + 12, len(C), ok_safe, ok_closed])
    if not (ok_safe and ok_closed): fails.append(("C_k", k))
print("check 2 (k, L, |C|, safe, closed):", res2, flush=True)
# 3
def simulate(R, T):
    x = [(R >> i) & 1 for i in range(max(1, R.bit_length()))]
    out = {}
    for t in range(T + 1):
        if t % 4 == 0: out[t] = x[:]
        x = x + [0, 0]
        x = [(DRIVE[t % 4] if i == 0 else x[i - 1]) ^ (x[i] | x[i + 1]) for i in range(len(x) - 1)]
    return out
seeds = json.load(open("block_census_W22.json"))["never_list"] + [2354, 6450]
res3 = []
Cs = {k: C_k(k) for k in range(2, 6)}
for R in seeds:
    rs = simulate(R, 2804)
    # a = first column off the orbit, minimised over both phases mod 8 (the defect's first two
    # cells match the orbit at one phase)
    a = min(next(j for j in range(200) if (rs[t] + [0] * 200)[j] != orbit_row0[j]) for t in (2796, 2800))
    k = (a - 1) // 7
    C, a2 = Cs[k]
    if a2 != a: fails.append(("a not 7k+1", R, a)); continue
    entry = None
    for t in range(0, 2801, 4):
        p = tuple((rs[t] + [0] * 64)[:a + 12])
        if entry is None and p in C: entry = t
        if entry is not None and rs[t][0] != 0: fails.append(("x1 after entry", R, t))
    if entry is None: fails.append(("never enters C_k", R))
    res3.append([R, a, k, entry])
print("check 3 (seed, a, k, entry time into C_k):", res3, flush=True)
# 4
L = 40
start = tuple(orbit_row0[:L])
par = {start: None}; q = deque([start]); bad = None
while q and bad is None:
    u = q.popleft()
    for zi, e in enumerate(EXTS):
        v = block_list(u, e)
        if v not in par:
            par[v] = (u, zi); q.append(v)
            if v[0] == 1: bad = v; break
path = []
v = bad
while par[v] is not None: u, zi = par[v]; path.append(zi); v = u
path.reverse()
u = start
for zi in path: u = block_list(u, EXTS[zi])
replay_ok = (u == bad and u[0] == 1)
if not replay_ok: fails.append(("bare orbit witness replay",))
print("check 4: bare orbit window 40, BFS states", len(par), "blocks to x_1 = 1:", len(path), "exteriors:", path, "replay ok", replay_ok)
out = dict(check2=res2, check3=res3, check4=dict(L=L, bfs_states=len(par), blocks=len(path), exteriors=path,
           replay_ok=replay_ok), failures=[list(map(str, f)) for f in fails])
json.dump(out, open("block_verify.json", "w"), indent=1)
print("FAILURES:", fails)
sys.exit(1 if fails else 0)
