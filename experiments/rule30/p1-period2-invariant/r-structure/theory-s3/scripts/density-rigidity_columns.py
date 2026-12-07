"""Zero-wall half-line under (L1): columns -1..-M as Boolean functions of the demand rho.

Reconstruction (left-permutivity): col_0 = 0, col_{-1}[2k] = 1 - rho_k, col_{-1}[2k+1] = 1,
col_{-m}[t] = col_{-(m-1)}[t+1] XOR (col_{-(m-1)}[t] OR col_{-(m-2)}[t]).
E_m(rho_0..rho_{floor((m-1)/2)}) := col_{-m}[0]   (even-time value of column -m)
O_m(rho_1..rho_{floor(m/2)})     := col_{-m}[1]   (odd-time value of column -m)
Shift invariance in k makes these the general even/odd values.

Constraint sets on rho: L1 (none), HC (no 11), HC5 (no 11, no 00000).
Usage: uv run --no-project --with numpy python density-rigidity_columns.py [M] [L]
"""
import sys
import itertools
import numpy as np

M = int(sys.argv[1]) if len(sys.argv) > 1 else 16
L = int(sys.argv[2]) if len(sys.argv) > 2 else 12
assert 2 * L >= M + 1, "window too short for depth M"

N = 1 << L
idx = np.arange(N, dtype=np.int64)
rho = np.zeros((N, L), dtype=np.uint8)
for j in range(L):
    rho[:, j] = (idx >> (L - 1 - j)) & 1  # rho_0 is the most significant bit

T = 2 * L
col = np.zeros((M + 1, T, N), dtype=np.uint8)  # col[m, t, window] = s(t, -m)
col[1, 0::2, :] = 1 - rho.T
col[1, 1::2, :] = 1
for m in range(2, M + 1):
    tmax = T - m + 1
    col[m, :tmax, :] = col[m - 1, 1:tmax + 1, :] ^ (col[m - 1, :tmax, :] | col[m - 2, :tmax, :])


def no11(w):
    return ~np.any(w[:, :-1] & w[:, 1:], axis=1) if w.shape[1] > 1 else np.ones(w.shape[0], bool)


def no00000(w):
    if w.shape[1] < 5:
        return np.ones(w.shape[0], bool)
    ok = np.ones(w.shape[0], bool)
    for a in range(w.shape[1] - 4):
        ok &= np.any(w[:, a:a + 5], axis=1)
    return ok


def allowed(cset, lo, hi):
    """Mask of windows whose sub-window rho_lo..rho_hi obeys cset (factor-closed, so local)."""
    w = rho[:, lo:hi + 1]
    if cset == "L1":
        return np.ones(N, bool)
    if cset == "HC":
        return no11(w)
    if cset == "HC5":
        return no11(w) & no00000(w)
    raise ValueError(cset)


def depends_on(vals, mask, lo, hi):
    """Variables in rho_lo..rho_hi the function actually reads on the allowed domain."""
    deps = []
    for j in range(lo, hi + 1):
        flip = idx ^ (1 << (L - 1 - j))
        both = mask & mask[flip]
        if np.any(vals[both] != vals[flip][both]):
            deps.append(j)
    return deps


def permutive_last(vals, mask, lo, hi):
    """On the allowed domain: every pair of windows differing only in rho_hi has different values."""
    flip = idx ^ (1 << (L - 1 - hi))
    both = mask & mask[flip]
    return bool(np.all(vals[both] != vals[flip][both])), int(both.sum())


def truth_table(vals, mask, lo, hi):
    rows = []
    seen = set()
    for i in np.nonzero(mask)[0]:
        key = tuple(int(x) for x in rho[i, lo:hi + 1])
        if key in seen:
            continue
        seen.add(key)
        rows.append((key, int(vals[i])))
    rows.sort()
    return rows


print(f"# zero-wall (L1) columns, M={M}, L={L}, windows={N}")
print("# E_m = even-time column -m as function of rho_0..rho_{(m-1)//2}; O_m = odd-time, rho_1..rho_{m//2}")
print()

summary = {}
for m in range(1, M + 1):
    for par, t in (("E", 0), ("O", 1)):
        lo = 0 if par == "E" else 1
        hi = (m - 1) // 2 if par == "E" else m // 2
        vals = col[m, t, :]
        line = [f"{par}_{m:<2d} vars rho_{lo}..rho_{hi}"]
        for cset in ("L1", "HC", "HC5"):
            mask = allowed(cset, lo, hi)
            if hi < lo:
                dep, const = [], f"const={int(vals[0])}"
                line.append(f"| {cset}: const={int(vals[0])}")
                continue
            deps = depends_on(vals, mask, lo, hi)
            u = np.unique(vals[mask])
            const = f"const={int(u[0])}" if len(u) == 1 else "nonconst"
            perm, npairs = permutive_last(vals, mask, lo, hi)
            ones = int(vals[mask].sum())
            line.append(f"| {cset}: {const} deps={deps} perm_last={perm}({npairs}) ones={ones}/{int(mask.sum())}")
            summary[(par, m, cset)] = (const, deps, perm)
        print("  ".join(line))
print()

print("# truth tables (allowed windows only) for m <= 10 under HC; format rho_lo..rho_hi -> value")
for m in range(1, min(M, 10) + 1):
    for par, t in (("E", 0), ("O", 1)):
        lo = 0 if par == "E" else 1
        hi = (m - 1) // 2 if par == "E" else m // 2
        if hi < lo:
            continue
        mask = allowed("HC", lo, hi)
        tt = truth_table(col[m, t, :], mask, lo, hi)
        ones = ["".join(map(str, k)) for k, v in tt if v == 1]
        zeros = ["".join(map(str, k)) for k, v in tt if v == 0]
        print(f"{par}_{m} (rho_{lo}..rho_{hi}) HC: ones={ones} zeros={zeros}")
print()

# ---- claimed identities, checked over all windows -------------------------------------------
r = rho
checks = []
def chk(name, cset, lhs, rhs, lo, hi):
    mask = allowed(cset, lo, hi)
    ok = bool(np.all(lhs[mask] == rhs[mask]))
    checks.append((name, cset, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {cset:3s} {name}")

E = lambda m: col[m, 0, :]
O = lambda m: col[m, 1, :]
one = np.ones(N, np.uint8)
chk("O_4 = rho_2 (L1 alone)", "L1", O(4), r[:, 2], 1, 2)
chk("O_5 = 1 - rho_1 (L1 alone)", "L1", O(5), 1 - r[:, 1], 1, 2)
chk("E_6 = rho_2 OR rho_0 rho_1 (L1 alone)", "L1", E(6), r[:, 2] | (r[:, 0] & r[:, 1]), 0, 2)
chk("E_5 = rho_2 XOR (rho_0 rho_1 OR (1-rho_1)) (L1 alone)", "L1", E(5), r[:, 2] ^ ((r[:, 0] & r[:, 1]) | (1 - r[:, 1])), 0, 2)
chk("E_5 = (1-rho_1)(1-rho_2)", "HC", E(5), (1 - r[:, 1]) & (1 - r[:, 2]), 0, 2)
chk("E_6 = (1-rho_1) rho_2", "HC", E(6), (1 - r[:, 1]) & r[:, 2], 0, 2)
chk("O_6 = (1-rho_2)(1-rho_3) XOR (1-rho_1)", "HC", O(6), ((1 - r[:, 2]) & (1 - r[:, 3])) ^ (1 - r[:, 1]), 1, 3)
chk("O_7 = 1 - [rho_1 rho_2 rho_3 = 001]", "HC", O(7), 1 - ((1 - r[:, 1]) & (1 - r[:, 2]) & r[:, 3]), 1, 3)
chk("E_3 + E_4 <= 1 (L1 alone)", "L1", (E(3).astype(int) + E(4) <= 1).astype(np.uint8), one, 0, 1)
print()

# ---- pocket lemma: rho_1 = 1 forces the even row ---------------------------------------------
print("# pocket: even rows E_1..E_M on HC windows with rho_1 = 1 (reading from the wall outward)")
mask = allowed("HC", 0, (M - 1) // 2) & (r[:, 1] == 1)
rows = {}
for i in np.nonzero(mask)[0]:
    key = tuple(int(x) for x in r[i, 0:(M - 1) // 2 + 1])
    rows[key] = "".join(str(int(col[m, 0, i])) for m in range(1, M + 1))
for key in sorted(rows):
    print("  rho=" + "".join(map(str, key)) + "  E_1..E_M=" + rows[key])
print()

# ---- aligned-pair bound on even rows -------------------------------------------------------
print("# aligned pairs at even times: max over allowed windows of E_{2j-1} + E_{2j}")
for cset in ("L1", "HC", "HC5"):
    out = []
    for j in range(1, M // 2 + 1):
        lo, hi = 0, (2 * j - 1) // 2
        mask = allowed(cset, lo, hi)
        s = E(2 * j - 1).astype(int) + E(2 * j)
        mx = int(s[mask].max())
        out.append(f"P_{j}={mx}")
        if mx == 2:
            wit = np.nonzero(mask & (s == 2))[0][0]
            out[-1] += "(e.g. rho=" + "".join(str(int(x)) for x in r[wit, lo:hi + 1]) + ")"
    print(f"  {cset:3s}: " + "  ".join(out))
print("# aligned pairs at odd times: max of O_{2j-1} + O_{2j} and of O_{2j} + O_{2j+1}")
for cset in ("HC5",):
    out = []
    for j in range(1, M // 2 + 1):
        lo, hi = 1, j
        mask = allowed(cset, lo, hi)
        s = O(2 * j - 1).astype(int) + O(2 * j)
        out.append(f"Q_{j}={int(s[mask].max())}")
    out2 = []
    for j in range(1, (M - 1) // 2 + 1):
        lo, hi = 1, (2 * j + 1) // 2
        mask = allowed(cset, lo, hi)
        s = O(2 * j).astype(int) + O(2 * j + 1)
        out2.append(f"Q'_{j}={int(s[mask].max())}")
    print(f"  {cset:3s}: " + "  ".join(out))
    print(f"  {cset:3s}: " + "  ".join(out2))
print()

# ---- even-row density: max of sum_{m<=2J} E_m over allowed windows ---------------------------
print("# even-row mass: max and min over HC5 windows of sum_{m=1}^{n} E_m, n = 1..M")
mask = allowed("HC5", 0, (M - 1) // 2)
cum = np.cumsum(col[1:M + 1, 0, :].astype(int), axis=0)
print("  n   : " + " ".join(f"{n:2d}" for n in range(1, M + 1)))
print("  max : " + " ".join(f"{int(cum[n - 1, mask].max()):2d}" for n in range(1, M + 1)))
print("  min : " + " ".join(f"{int(cum[n - 1, mask].min()):2d}" for n in range(1, M + 1)))
print()

# ---- left-frame patterns realizable in even rows ---------------------------------------------
print("# left-frame test: even-row windows (E_{e}, E_{e-1}, ..., E_{e-8}) = (D_0..D_8) = (1,1,0,c,1,c,c,0,d)")
print("#   realizable at edge position e under HC5, with E_{e+1..e+z} = 0 for the largest z inside the window")
mask = allowed("HC5", 0, (M - 1) // 2)
for e in range(9, M + 1):
    for c in (0, 1):
        pat = [1, 1, 0, c, 1, c, c, 0]
        ok = mask.copy()
        for off, v in enumerate(pat):
            ok &= (E(e - off) == v)
        if not ok.any():
            print(f"  e={e:2d} c={c}: frame (1,1,0,{c},1,{c},{c},0,*) NOT realizable")
            continue
        zs = np.zeros(N, int)
        alive = ok.copy()
        for z in range(1, M - e + 1):
            alive &= (E(e + z) == 0)
            zs[alive] += 1
        print(f"  e={e:2d} c={c}: realizable, windows={int(ok.sum())}, max zeros beyond edge inside window={int(zs[ok].max())} (window allows {M - e})")
print()
print("ALL_CHECKS_PASS" if all(ok for _, _, ok in checks) else "SOME_CHECKS_FAIL")
