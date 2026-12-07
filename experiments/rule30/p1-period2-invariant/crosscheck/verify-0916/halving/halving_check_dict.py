"""Independent check of the Theorem and consequences 1-3 of RESULTS-FORWARD-HALVING-LEMMA.md for
k = 0..K, with a per-cell dict simulation (no numpy) and exhaustive filtering (no level extension).

For each k, over all 2^(2k+2) seeds x_1..x_(2k+2) (zeros beyond):
  (H)   for every prefix x_1..x_(2k+1) exactly one x_(2k+2) gives C_k = 1, C_k = s(2k,-2)^s(2k,-1).
  (LC)  C_k is unchanged under all 2^P assignments of P extra bits x_(2k+3)..x_(2k+2+P).
  (CNT) the survivors of C_0..C_k (each computed by its own simulation, not by extension) number
        2^(k+1), and are exactly one per assignment of the odd bits x_1, x_3, ..., x_(2k+1).
  (TRI) rho_j = 1 - s(2j,-1) on survivors: flipping x_(2j+1) (evens re-forced) leaves rho_0..rho_(j-1)
        unchanged and flips rho_j, for every survivor and every j <= k.  This is the triangular
        unit-diagonal structure, stronger than the distinctness the document's script checks.
  (BIJ) the rho prefixes of survivors are all 2^(k+1) words.
  (L2)  level 2 is {x_2 = 1 XOR x_1}.
Exit 0 iff every check passes."""
import sys
from itertools import product

K = int(sys.argv[1]) if len(sys.argv) > 1 else 6
P = int(sys.argv[2]) if len(sys.argv) > 2 else 3


def step(cells, t):
    lo = min(cells)
    nxt = {}
    for i in range(lo - 1, 0):
        left = cells.get(i - 1, 0)
        mid = cells.get(i, 0)
        right = (t % 2) if i + 1 == 0 else cells.get(i + 1, 0)
        nxt[i] = left ^ (mid | right)
    return nxt


def run(x, t_max):
    """x: tuple, x[m-1] = x_m.  Returns list of (s(t,-1), s(t,-2)) for t = 0..t_max."""
    cells = {-(m + 1): x[m] for m in range(len(x))}
    out = []
    for t in range(t_max + 1):
        out.append((cells.get(-1, 0), cells.get(-2, 0)))
        if t < t_max:
            cells = step(cells, t)
    return out


def conditions(x, k):
    """(C_0..C_k, rho_0..rho_k) for seed x."""
    tr = run(x, 2 * k)
    C = tuple(tr[2 * j][1] ^ tr[2 * j][0] for j in range(k + 1))
    rho = tuple(1 - tr[2 * j][0] for j in range(k + 1))
    return C, rho


ok = True
for k in range(K + 1):
    L = 2 * k + 2
    seeds = list(product((0, 1), repeat=L))
    info = {x: conditions(x, k) for x in seeds}
    # (H)
    h_ok = True
    for pre in product((0, 1), repeat=L - 1):
        hits = sum(info[pre + (b,)][0][k] for b in (0, 1))
        if hits != 1:
            h_ok = False
    # (LC): all paddings
    lc_ok = True
    for x in seeds:
        base = info[x][0][k]
        for pad in product((0, 1), repeat=P):
            if conditions(x + pad, k)[0][k] != base:
                lc_ok = False
    # (CNT)
    surv = [x for x in seeds if all(c == 1 for c in info[x][0])]
    cnt_ok = len(surv) == (1 << (k + 1))
    by_odd = {}
    for x in surv:
        key = tuple(x[2 * j] for j in range(k + 1))       # x_1, x_3, ..., x_(2k+1)
        by_odd.setdefault(key, []).append(x)
    one_per_odd = len(by_odd) == (1 << (k + 1)) and all(len(v) == 1 for v in by_odd.values())
    # (TRI)
    tri_ok = one_per_odd
    if one_per_odd:
        for key, (x,) in by_odd.items():
            rho = info[x][1]
            for j in range(k + 1):
                key2 = key[:j] + (1 - key[j],) + key[j + 1:]
                (y,) = by_odd[key2]
                rho2 = info[y][1]
                if rho2[:j] != rho[:j] or rho2[j] == rho[j]:
                    tri_ok = False
    # (BIJ)
    bij_ok = len({info[x][1] for x in surv}) == (1 << (k + 1))
    # (L2)
    l2_ok = True
    if k == 0:
        l2_ok = set(surv) == {(0, 1), (1, 0)}
    line = (f"k={k} L={L}: (H) {'PASS' if h_ok else 'FAIL'}  (LC,{P} pad bits all {1 << P}) {'PASS' if lc_ok else 'FAIL'}  "
            f"(CNT) {len(surv)} {'PASS' if cnt_ok else 'FAIL'}  one-per-odd {'PASS' if one_per_odd else 'FAIL'}  "
            f"(TRI) {'PASS' if tri_ok else 'FAIL'}  (BIJ) {'PASS' if bij_ok else 'FAIL'}"
            + (f"  (L2) {'PASS' if l2_ok else 'FAIL'}" if k == 0 else ""))
    print(line, flush=True)
    ok = ok and h_ok and lc_ok and cnt_ok and one_per_odd and tri_ok and bij_ok and l2_ok
print("ALL PASS" if ok else "FAILURE")
sys.exit(0 if ok else 1)
