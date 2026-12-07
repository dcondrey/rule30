"""Independent re-check of machines.json and the RESULTS.md claims.

Uses bit-list coordinate rules, a direct cell simulation of the zero-wall left
half-plane, a numpy singleton row engine and the three-state itinerary
automaton K_g of the P3 itinerary document (never the H/B0 integer formulas of
compare_machines.py for the digit claims). Writes verification.json with
sha256 of RESULTS.md and every artifact. Two corrupted-input controls must fail.
"""
import copy
import hashlib
import json
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def bits_of(x, n):
    return [(x >> i) & 1 for i in range(n)]


def val(b):
    return sum(v << i for i, v in enumerate(b))


def g_bits(b, inject):
    """Coordinate rule y_j = b_j ^ (b_(j-1) | b_(j-2)) ^ inject_j (inject may read b_0)."""
    n = len(b)
    y = [b[j] ^ ((b[j - 1] if j >= 1 else 0) | (b[j - 2] if j >= 2 else 0)) for j in range(n)]
    for j, v in inject(b).items():
        if j < n:
            y[j] ^= v
    return y


INJ = {"G": lambda b: {}, "B0": lambda b: {0: 1}, "C0": lambda b: {0: 1, 1: 1 - b[0]}}


def cycle_counts(name, m):
    n = 1 << m
    img = [val(g_bits(bits_of(x, m), INJ[name])) for x in range(n)]
    assert sorted(img) == list(range(n))
    seen = [False] * n
    cyc = 0
    for s in range(n):
        if not seen[s]:
            cyc += 1
            x = s
            while not seen[x]:
                seen[x] = True
                x = img[x]
    return cyc


def check_cycles(d, mcheck=13):
    errs = []
    for name in ("G", "B0", "C0"):
        for m in range(1, mcheck + 1):
            if cycle_counts(name, m) != d["cycles"][name][m - 1]["cycles"]:
                errs.append(f"{name} m={m} cycle count")
    for m in range(2, len(d["cycles"]["G"]) + 1):  # subsystem chain G = G|even + C0|odd
        if d["cycles"]["G"][m - 1]["cycles"] != d["cycles"]["G"][m - 2]["cycles"] + d["cycles"]["C0"][m - 2]["cycles"]:
            errs.append(f"chain m={m}")
    for name in ("G", "B0", "C0"):  # cycle type sums to 2^m
        for r in d["cycles"][name]:
            if sum(int(k) * v for k, v in r["cycle_type"].items()) != 1 << r["m"]:
                errs.append(f"{name} m={r['m']} type sum")
    for a, b in (("G", "B0"), ("G", "C0"), ("B0", "C0")):
        eq = [r["m"] for r, s in zip(d["cycles"][a], d["cycles"][b]) if r["cycle_type"] == s["cycle_type"]]
        want = [1] if (a, b) == ("B0", "C0") else []
        if eq != want:
            errs.append(f"{a}~{b} equal cycle types at {eq}")
    return errs


def check_periodic_points():
    n = 200
    third = [1 if j % 2 == 0 else 0 for j in range(n)]      # -1/3
    twothird = [1 if j % 2 == 1 else 0 for j in range(n)]   # -2/3
    ok = g_bits(third, INJ["C0"])[: n - 4] == twothird[: n - 4] and g_bits(twothird, INJ["C0"])[: n - 4] == third[: n - 4]
    b0_mod8_single = cycle_counts("B0", 3) == 1
    g_fix0 = g_bits([0] * 8, INJ["G"]) == [0] * 8
    return {"C0 swaps -1/3,-2/3": ok, "B0 single 8-cycle mod 8": b0_mod8_single, "G(0)=0": g_fix0}


def lhp_column(x, T):
    """Direct zero-wall left half-plane: cells -1,-2,...; returns column -1 for t<T."""
    W = x.bit_length() + T + 3
    row = [(x >> k) & 1 for k in range(W)]  # row[k] = cell -(k+1)
    col = []
    for _ in range(T):
        col.append(row[0])
        new = []
        for k in range(W):
            left = row[k + 1] if k + 1 < W else 0
            right = row[k - 1] if k >= 1 else 0  # k=0: right neighbour is the wall (0)
            new.append(left ^ (row[k] | right))
        row = new
    return col


def h0(x):
    return (x >> 1) ^ (x | (x << 1))


def check_h0_is_lhp(L=8, T=40):
    bad = 0
    for x in range(1 << L):
        y = x
        col = lhp_column(x, T)
        for t in range(T):
            if (y & 1) != col[t]:
                bad += 1
                break
            y = h0(y)
    return bad


def check_psi_isometry(samples=300, n=64, seed=7):
    rng = random.Random(seed)
    bad = 0
    for _ in range(samples):
        x = rng.getrandbits(n)
        d = rng.randrange(0, n - 8)
        y = x ^ (1 << d) ^ (rng.getrandbits(n) << (d + 1)) & ((1 << n) - 1)
        px, py = lhp_column(x, n - 4), lhp_column(y, n - 4)
        first = next((i for i in range(n - 4) if px[i] != py[i]), None)
        if first != d:
            bad += 1
    return bad


def a3_first_zero(Rmax):
    out = []
    for R in range(Rmax + 1):
        N = 2 * R + 2
        bits = ("0110010" * (N // 7 + 2))[:N]
        a = sum(int(c) << i for i, c in enumerate(bits))
        col = lhp_column(a, N + 60)
        out.append(next(j for j in range(len(col) // 2) if col[2 * j + 1] == 0))
    return out


def apzero_numpy(L, pmax, horizon):
    X = np.arange(1 << L, dtype=np.int64)
    W = L + horizon + 3
    row = ((X[:, None] >> np.arange(W)[None, :]) & 1).astype(np.uint8)
    col = np.zeros((1 << L, horizon), dtype=np.uint8)
    for t in range(horizon):
        col[:, t] = row[:, 0]
        left = np.concatenate([row[:, 1:], np.zeros((row.shape[0], 1), np.uint8)], axis=1)
        right = np.concatenate([np.zeros((row.shape[0], 1), np.uint8), row[:, :-1]], axis=1)
        row = left ^ (row | right)
    res = {}
    for p in range(2, pmax + 1):
        for r in range(p):
            sub = col[:, r::p]
            has0 = (sub == 0).any(axis=1)
            if not has0.all():
                return None
            res[f"{p},{r}"] = int((sub == 0).argmax(axis=1).max())
    return res


# itinerary automaton K_g (P3 itinerary document, section 2)
PERM = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
PSI = {0: "A", 1: "B", 2: "C", 3: "C"}


def k_apply(state, digits, perm=PERM):
    out = []
    for dg in digits:
        e = perm[state][dg]
        out.append(e)
        state = PSI[e]
    return out


def singleton_rows(T):
    W = 2 * T + 5
    off = T + 2
    row = np.zeros(W, dtype=np.uint8)
    row[off] = 1
    rows = [row.copy()]
    for _ in range(T):
        left = np.roll(row, 1)
        right = np.roll(row, -1)
        row = left ^ (row | right)
        rows.append(row.copy())
    return rows, off


def check_digit_cells(hmax=200, perm=PERM):
    rows, off = singleton_rows(2 * hmax + 3)
    ndig = hmax + 2
    orbit = [[0] * ndig]
    for _ in range(hmax + 3):
        orbit.append(k_apply("B", orbit[-1], perm))
    bad = 0
    for h in range(1, hmax + 1):
        for e in (0, 1):
            dg = orbit[h + 1 + e][h - 1]
            n = 2 * h + e
            low, high = dg & 1, dg >> 1
            want_low = rows[n][off + e]      # cell e
            want_high = rows[n][off + e - 1]  # cell e-1
            if low != want_low or high != want_high:
                bad += 1
    return bad


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_checks(d):
    res = {}
    res["cycle_errors"] = check_cycles(d)
    pp = check_periodic_points()
    res["periodic_points"] = pp
    res["h0_equals_direct_lhp_failures"] = check_h0_is_lhp()
    res["psi0_isometry_failures"] = check_psi_isometry()
    a3 = a3_first_zero(40)
    res["a3_matches_saved"] = a3 == [r["first_zero_j_on_odd_progression"] for r in d["a3"]]
    res["a3_first_zero_ge_R_plus_1"] = all(j >= R + 1 for R, j in enumerate(a3))
    ap = apzero_numpy(14, 5, 400)
    res["apzero_matches_saved"] = ap == d["apzero"]["max_first_zero_m"] and d["apzero"]["unresolved"] == []
    res["digit_cell_failures"] = check_digit_cells()
    res["saved_identities_zero_failures"] = all(v == 0 for v in d["identities"]["failures"].values()) \
        and d["identities"]["singleton_G^t(1)==1+2(t mod 2)+4 B0^t(0)_t<400_failures"] == 0
    res["saved_digits_center"] = d["digits"]["center_bit_matches"] == d["digits"]["of"]
    res["saved_b0_periods_prefix"] = d["B0_zero_orbit_period_mod_4^m_m1to10"][:3] == [4, 8, 32] and all(
        P >= m + 1 for m, P in enumerate(d["B0_zero_orbit_period_mod_4^m_m1to10"], start=1))
    ok = (not res["cycle_errors"] and all(pp.values()) and res["h0_equals_direct_lhp_failures"] == 0
          and res["psi0_isometry_failures"] == 0 and res["a3_matches_saved"] and res["a3_first_zero_ge_R_plus_1"]
          and res["apzero_matches_saved"] and res["digit_cell_failures"] == 0 and res["saved_identities_zero_failures"]
          and res["saved_digits_center"] and res["saved_b0_periods_prefix"])
    return ok, res


def main():
    d = json.loads((HERE / "machines.json").read_text())
    ok, res = run_checks(d)
    # control 1: corrupted artifact (one cycle count off by one) must fail
    bad = copy.deepcopy(d)
    bad["cycles"]["C0"][11]["cycles"] += 1
    ctrl1_failed = bool(check_cycles(bad))
    # control 2: wrong itinerary automaton (P_B root permutation replaced) must break the digit identity
    wrong = dict(PERM)
    wrong["B"] = (1, 0, 3, 2)
    ctrl2_failed = check_digit_cells(hmax=40, perm=wrong) > 0
    status = "PASS" if ok and ctrl1_failed and ctrl2_failed else "FAIL"
    arts = ["RESULTS.md", "SCOPE.md", "machines.json", "compare_machines.py", "verify_machines.py"]
    out = {"status": status, "checks": res,
           "controls": {"corrupted_cycle_count_rejected": ctrl1_failed, "wrong_B_automaton_rejected": ctrl2_failed},
           "sha256": {a: sha(HERE / a) for a in arts}}
    (HERE / "verification.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))
    raise SystemExit(0 if status == "PASS" else 1)


if __name__ == "__main__":
    main()
