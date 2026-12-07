"""One-defect family on a wide grid: settled-regime window law per a, transient difference positions, kE determination."""
import sys, json
from collections import defaultdict, Counter
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
from psi_kernel import Endpoint, psi

def s(t): return "".join(map(str, t))
def state(W):
    e = Endpoint()
    for x in W: e.append(x)
    return tuple(e.column), tuple(e.diagonal)
def least_period(seq):
    for p in range(1, len(seq) // 2 + 1):
        if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
            return p
    return None
def kE(d):
    return (next((j for j, x in enumerate(d) if x != 0), len(d)), next((j for j, x in enumerate(d) if x != 1), len(d)))

A_MAX, B_MAX = 45, 70
st = {}
ke = {}
for a in range(2, A_MAX + 1):
    for b in range(0, B_MAX + 1):
        W = (1, 2) * a + (2,) + (1, 2) * b
        st[(a, b)] = state(W)
        q, d = psi(W)
        ke[(a, b)] = kE(d)
print(f"grid a=2..{A_MAX}, b=0..{B_MAX}: {len(st)} words; max kE = {max(max(v) for v in ke.values())}")
print("kE histogram (max over c):", sorted(Counter(max(v) for v in ke.values()).items()))
print("argmax:", [k for k, v in ke.items() if max(v) == max(max(v) for v in ke.values())])

# 1. prepend law: BREAK iff 1 <= b < a ?
breaks = [(a, b) for (a, b), (col, _) in st.items() if b >= 1 and col[2:] != st[(a, b - 1)][0]]
print("prepend breaks: count", len(breaks), "| all satisfy 1<=b<a:", all(1 <= b < a for a, b in breaks),
      "| all (a,b) with 1<=b<a break:", all((a, b) in set(breaks) for a in range(2, A_MAX + 1) for b in range(1, a)))

# 2. settled regime b >= a: window law with a per-a sequence; period; dependence on a
Dseq = {}
for a in range(2, A_MAX + 1):
    D = {}
    ok = True
    for b in range(a, B_MAX + 1):
        dia = st[(a, b)][1]
        n = 2 * a + 1 + 2 * b
        # window index: assume dia(a,b) occupies [2b - 2a - ?]; use relative: dia(a,b+1) must equal dia(a,b)[2:] + 4 new
        if b > a:
            prev = st[(a, b - 1)][1]
            if dia[: len(prev) - 2] != prev[2:]:
                ok = False
        for i, v in enumerate(dia):
            D[2 * b + i] = v
    seq = [D[i] for i in range(min(D), max(D) + 1)]
    Dseq[a] = (ok, least_period(seq), s(seq[:56]))
print("\nsettled regime window law per a (ok, period, first 56):")
for a in range(2, A_MAX + 1):
    print(a, Dseq[a][0], Dseq[a][1], Dseq[a][2])
per28 = {a: Dseq[a][2][:28] for a in Dseq if Dseq[a][1] == 28}
blocks = {}
for a, blk in per28.items():
    # canonical rotation
    rots = [blk[i:] + blk[:i] for i in range(28)]
    canon = min(rots)
    blocks.setdefault(canon, []).append(a)
print("\ndistinct period-28 sequences up to rotation in the settled regime:", len(blocks))
for canon, alist in blocks.items():
    print(" ", canon, "a in", alist)

# 3. transient difference positions for a = 10, 20, 30
for a in (10, 20, 30):
    print(f"\ntransient a={a}: positions (from the front, after dropping the new pair) where col(a,b)[2:] != col(a,b-1)")
    for b in range(1, a + 2):
        col, colp = st[(a, b)][0], st[(a, b - 1)][0]
        diff = [i for i in range(len(colp)) if col[2 + i] != colp[i]]
        print(f"  b={b:2d} len={len(colp):3d} ndiff={len(diff):3d} range={(diff[0], diff[-1]) if diff else None}")

# 4. determination of kE by residues, settled regime only (b >= a + 1)
for mod in (14, 28, 56):
    cls = defaultdict(set)
    for (a, b), v in ke.items():
        if b >= a + 1:
            cls[(a % mod, b % mod)].add(v)
    multi = [k for k, v in cls.items() if len(v) > 1]
    sizes = Counter(len([1 for (a, b) in ke if b >= a + 1 and (a % mod, b % mod) == k]) for k in cls)
    print(f"\nsettled kE determined by (a mod {mod}, b mod {mod}): {not multi} | classes {len(cls)}, with >1 value {len(multi)} | class-size histogram {sorted(sizes.items())[:6]}")
# kE as function of (a mod 14, (b - a) mod 28)?
for mod_a, mod_d in ((14, 28), (28, 28), (14, 56), (28, 56)):
    cls = defaultdict(set)
    for (a, b), v in ke.items():
        if b >= a + 1:
            cls[(a % mod_a, (b - a) % mod_d)].add(v)
    multi = [k for k, v in cls.items() if len(v) > 1]
    print(f"settled kE determined by (a mod {mod_a}, (b-a) mod {mod_d}): {not multi} (classes {len(cls)}, multi {len(multi)})")
json.dump({f"{a},{b}": v for (a, b), v in ke.items()}, open(sys.argv[1], "w"))
