"""Independent check of Lemmas A, B, C, D, F(permutivity), G-consistency and the small (C) claims
of attempt-density-rigidity.md.

Pure-Python reconstruction (no numpy), then two validations that do not reuse the recurrence:
 (V1) the reconstructed array obeys the zero-wall Rule 30 at every interior cell;
 (V2) forward simulation of the zero-wall half-line from the reconstructed time-0 row agrees with
      the reconstruction inside the light cone.
Usage: uv run --no-project --with numpy python refute_density-rigidity_lemmas.py [L]
"""
import itertools
import sys

L = int(sys.argv[1]) if len(sys.argv) > 1 else 12
T = 2 * L
M = 2 * L - 1
fails = []


def reconstruct(rho):
    """A[t][m] = s(t,-m) for 0 <= t <= T-m, m = 0..M, from col_0 = 0 and the (L1) column."""
    A = [[None] * (M + 1) for _ in range(T + 1)]
    for t in range(T + 1):
        A[t][0] = 0
    for t in range(T):
        A[t][1] = 1 if t % 2 else 1 - rho[t // 2]
    for m in range(2, M + 1):
        for t in range(T - m + 1):
            A[t][m] = A[t + 1][m - 1] ^ (A[t][m - 1] | A[t][m - 2])
    return A


def forward_zero_wall(row, steps):
    """row[m-1] = s(0,-m), m = 1..len(row); cells beyond are 0; wall s(t,0) = 0."""
    n = len(row)
    cur = list(row)
    out = [cur]
    for _ in range(steps):
        nxt = [0] * n
        for m in range(1, n + 1):
            left = cur[m] if m + 1 <= n else 0          # s(t,-(m+1))
            here = cur[m - 1]
            right = cur[m - 2] if m >= 2 else 0          # s(t,-(m-1)), wall for m = 1
            nxt[m - 1] = left ^ (here | right)
        cur = nxt
        out.append(cur)
    return out


def hc(w):
    return all(not (w[i] and w[i + 1]) for i in range(len(w) - 1))


def hc5(w):
    return hc(w) and all(any(w[i:i + 5]) for i in range(len(w) - 4))


windows = list(itertools.product((0, 1), repeat=L))
arrays = {}
for rho in windows:
    A = reconstruct(rho)
    arrays[rho] = A

# V1: rule at every interior cell (t+1,-m), m >= 1: s(t+1,-m) = s(t,-(m+1)) XOR (s(t,-m) OR s(t,-(m-1)))
bad = 0
for rho, A in arrays.items():
    for m in range(1, M):
        for t in range(T - m - 1 + 1):
            if t + 1 <= T - m and t <= T - m - 1:
                if A[t + 1][m] != (A[t][m + 1] ^ (A[t][m] | A[t][m - 1])):
                    bad += 1
print(f"V1 rule-consistency violations: {bad}")
if bad:
    fails.append("V1")

# V2: forward simulation from xhat inside the light cone t + m <= M
bad = 0
for rho, A in list(arrays.items())[:: max(1, len(arrays) // 512)]:
    row = [A[0][m] for m in range(1, M + 1)]
    sim = forward_zero_wall(row, T)
    for t in range(T):
        for m in range(1, M + 1 - t):
            if A[t][m] != sim[t][m - 1]:
                bad += 1
print(f"V2 forward-simulation mismatches inside light cone: {bad}")
if bad:
    fails.append("V2")


def E(A, m):
    return A[0][m]


def O(A, m):
    return A[1][m]


def check(name, pred_set, fn):
    ok = True
    witness = None
    for rho, A in arrays.items():
        if not pred_set(rho):
            continue
        if not fn(rho, A):
            ok = False
            witness = rho
            break
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + ("" if ok else f"  witness rho={''.join(map(str, witness))}"))
    if not ok:
        fails.append(name)


L1 = lambda r: True
r = lambda rho, j: rho[j]
# cited identities (setting)
check("E_1 = 1-r0 (L1)", L1, lambda rho, A: E(A, 1) == 1 - r(rho, 0))
check("E_2 = r0 (L1)", L1, lambda rho, A: E(A, 2) == r(rho, 0))
check("O_2 = r1 (L1)", L1, lambda rho, A: O(A, 2) == r(rho, 1))
check("E_3 = 1-r1 (L1)", L1, lambda rho, A: E(A, 3) == 1 - r(rho, 1))
check("O_3 = 1-r1 (L1)", L1, lambda rho, A: O(A, 3) == 1 - r(rho, 1))
check("E_4 = r0 r1 (L1)", L1, lambda rho, A: E(A, 4) == (r(rho, 0) & r(rho, 1)))
# Lemma A
check("A: O_4 = r2 (L1)", L1, lambda rho, A: O(A, 4) == r(rho, 2))
check("A: O_5 = 1-r1 (L1)", L1, lambda rho, A: O(A, 5) == 1 - r(rho, 1))
check("A: E_6 = r2 OR r0 r1 (L1)", L1, lambda rho, A: E(A, 6) == (r(rho, 2) | (r(rho, 0) & r(rho, 1))))
check("E_5 = r2 XOR (r0 r1 OR (1-r1)) (L1)", L1, lambda rho, A: E(A, 5) == (r(rho, 2) ^ ((r(rho, 0) & r(rho, 1)) | (1 - r(rho, 1)))))
# Lemma B (HC)
check("B: O_6 = (1-r2)(1-r3) XOR (1-r1) (HC)", hc, lambda rho, A: O(A, 6) == (((1 - r(rho, 2)) & (1 - r(rho, 3))) ^ (1 - r(rho, 1))))
check("B: O_7 = 1-(1-r1)(1-r2)r3 (HC)", hc, lambda rho, A: O(A, 7) == 1 - ((1 - r(rho, 1)) & (1 - r(rho, 2)) & r(rho, 3)))
check("B: E_7 = (1-r2)(1-r3) (HC)", hc, lambda rho, A: E(A, 7) == ((1 - r(rho, 2)) & (1 - r(rho, 3))))
check("B: E_8 = r1 r3 (HC)", hc, lambda rho, A: E(A, 8) == (r(rho, 1) & r(rho, 3)))
check("E_5 = (1-r1)(1-r2) (HC)", hc, lambda rho, A: E(A, 5) == ((1 - r(rho, 1)) & (1 - r(rho, 2))))
check("E_6 = r2 (HC)", hc, lambda rho, A: E(A, 6) == r(rho, 2))
# Lemma B under L1 alone must FAIL somewhere (the hard-core hypothesis is used): report
for name, fn in (("O_6 formula", lambda rho, A: O(A, 6) == (((1 - r(rho, 2)) & (1 - r(rho, 3))) ^ (1 - r(rho, 1)))),
                 ("E_8 = r1 r3", lambda rho, A: E(A, 8) == (r(rho, 1) & r(rho, 3)))):
    bad = [rho for rho, A in arrays.items() if not fn(rho, A)]
    print(f"  info: {name} under L1 alone fails on {len(bad)}/{len(arrays)} windows (hard-core is needed)")
# Lemma C (pocket)
check("C: r1=1 -> (E_8..E_1) = (r3,1-r3,0,0,0,0,0,1) (HC)", lambda rho: hc(rho) and rho[1] == 1,
      lambda rho, A: [E(A, m) for m in range(8, 0, -1)] == [r(rho, 3), 1 - r(rho, 3), 0, 0, 0, 0, 0, 1])
# Lemma D
check("D: P_1 = 1 (HC)", hc, lambda rho, A: E(A, 1) + E(A, 2) == 1)
check("D: P_2 = 1-r1 (HC)", hc, lambda rho, A: E(A, 3) + E(A, 4) == 1 - r(rho, 1))
check("D: P_3 = 1-r1 (HC)", hc, lambda rho, A: E(A, 5) + E(A, 6) == 1 - r(rho, 1))
check("D: P_4 <= 1 (HC)", hc, lambda rho, A: E(A, 7) + E(A, 8) <= 1)
p5 = {rho: E(A, 9) + E(A, 10) for rho, A in arrays.items() if hc5(rho[:5])}
w5 = sorted({rho[:5] for rho, v in p5.items() if v == 2})
print(f"  P_5 = 2 witnesses (rho_0..rho_4, HC5): {[''.join(map(str, w)) for w in w5]}  (doc: 00101)")
if (0, 0, 1, 0, 1) not in w5:
    fails.append("P_5 witness")
for j in range(5, M // 2 + 1):
    mx = max(E(A, 2 * j - 1) + E(A, 2 * j) for rho, A in arrays.items() if hc5(rho[: (2 * j - 1) // 2 + 1]))
    if mx != 2:
        fails.append(f"P_{j}")
print(f"  P_j = 2 for all j = 5..{M // 2} under HC5: {'yes' if all(f'P_{j}' not in fails for j in range(5, M // 2 + 1)) else 'NO'}")

# Lemma F ingredient: permutivity in the last variable under L1 alone, E_m (m odd), O_m (m even)
for m in range(1, M + 1):
    for par in ("E", "O"):
        if (par == "E" and m % 2 == 1) or (par == "O" and m % 2 == 0):
            hi = (m - 1) // 2 if par == "E" else m // 2
            ok = True
            for rho, A in arrays.items():
                flip = list(rho)
                flip[hi] ^= 1
                B = arrays[tuple(flip)]
                v1 = E(A, m) if par == "E" else O(A, m)
                v2 = E(B, m) if par == "E" else O(B, m)
                if v1 == v2:
                    ok = False
                    break
            if not ok:
                fails.append(f"perm {par}_{m}")
print(f"  permutive-parity columns permutive in last variable under L1, m <= {M}: {'yes' if not any(f.startswith('perm') for f in fails) else 'NO'}")

# (C) step 3: columns constant on HC / HC5 windows to depth 16
for cset, pred in (("HC", hc), ("HC5", hc5)):
    consts = []
    for m in range(1, min(M, 16) + 1):
        for par in ("E", "O"):
            hi = (m - 1) // 2 if par == "E" else m // 2
            lo = 0 if par == "E" else 1
            vals = {(E(A, m) if par == "E" else O(A, m)) for rho, A in arrays.items() if pred(rho[lo:hi + 1])}
            if len(vals) == 1:
                consts.append(f"{par}_{m}={vals.pop()}")
    print(f"  constant columns to depth 16 on {cset} windows: {consts}  (doc: O_1=1, E_4=0)")
    if consts != ["O_1=1", "E_4=0"]:
        fails.append(f"const {cset}")

# (C) step 10: (01)^inf gives (1 0^6)^inf; even-row mass at n = 16
rho01 = tuple((j % 2) for j in range(L))
row01 = [E(arrays[rho01], m) for m in range(1, M + 1)]
print(f"  rho=(01)^inf: E_1..E_{M} = {''.join(map(str, row01))}")
if any(row01[i] != (1 if i % 7 == 0 else 0) for i in range(M)):
    fails.append("(01)^inf")
masses = [sum(E(A, m) for m in range(1, 17)) for rho, A in arrays.items() if hc5(rho[:8])]
print(f"  even-row mass of E_1..E_16 over HC5 windows: min={min(masses)} max={max(masses)}  (doc: 2, 10)")
if (min(masses), max(masses)) != (2, 10):
    fails.append("mass")

print("ALL_OK" if not fails else f"FAILURES: {fails}")
