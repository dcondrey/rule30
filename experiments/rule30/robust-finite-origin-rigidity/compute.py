"""Exact controls for the robust finite-origin rigidity note (see SCOPE.md).

C1  noisy-CA decay: |P_eps^t psi(x)| <= (1-2eps)^t/2 and exact sign flip in x_{-t}.
C2  telescoping identity psi - R = G - G o F along the singleton orbit.
C3  exact invariance defect and bias of Bernoulli(eps) = N_eps(delta_{0^Z}).
C4  noisy mixture N_eps(1/2 delta_0 + 1/2 fair): cylinder oscillation of q_0.
C5  left-edge geometry and minimal transport depth for left-finite rows.

Writes results.json beside this file. Run:
    uv run --no-project python experiments/rule30/robust-finite-origin-rigidity/compute.py
"""

from __future__ import annotations

import json
import random
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 1e-12


def rule30_bits(l: int, c: int, r: int) -> int:
    return l ^ (c | r)


# ---------- C1: exact noisy-CA expectation of x_0 after t steps ----------

def step_dist(dist: np.ndarray, w: int, eps: float) -> np.ndarray:
    """dist over 2^w window states (bit j = site j of window, left to right).
    Returns distribution over 2^(w-2) states after F then independent flips."""
    n = w - 2
    idx = np.arange(1 << w)
    out_state = np.zeros(1 << w, dtype=np.int64)
    for j in range(n):
        l = (idx >> j) & 1
        c = (idx >> (j + 1)) & 1
        r = (idx >> (j + 2)) & 1
        out_state |= ((l ^ (c | r)) << j)
    new = np.bincount(out_state, weights=dist, minlength=1 << n)
    # independent bit flips, axis by axis
    for j in range(n):
        new = new.reshape((1 << (n - 1 - j), 2, 1 << j))
        a, b = new[:, 0, :].copy(), new[:, 1, :].copy()
        new[:, 0, :] = (1 - eps) * a + eps * b
        new[:, 1, :] = eps * a + (1 - eps) * b
        new = new.reshape(-1)
    return new


def p_t_psi(window: list[int], t: int, eps: float) -> float:
    """P_eps^t psi(x) where window = x_{-t..t}; psi(x)=x_0-1/2,
    P_eps h(x)=E[h(N_eps(F x))]."""
    assert len(window) == 2 * t + 1
    if t == 0:
        return window[0] - 0.5
    w = 2 * t + 1
    state = sum(b << j for j, b in enumerate(window))
    dist = np.zeros(1 << w)
    dist[state] = 1.0
    for _ in range(t):
        dist = step_dist(dist, w, eps)
        w -= 2
    return float(dist[1] - 0.5)


def c1() -> dict:
    rng = random.Random(20260929)
    out = {"eps": [], "rows": []}
    worst_ratio = 0.0
    max_flip_err = 0.0
    count = 0
    per_t = {}
    for eps in (0.1, 0.25):
        out["eps"].append(eps)
        for t in range(1, 10):
            if t <= 3:
                windows = [list(b) for b in product((0, 1), repeat=2 * t + 1)]
            else:
                windows = [[rng.randint(0, 1) for _ in range(2 * t + 1)] for _ in range(40 if t <= 7 else 8)]
            bound = (1 - 2 * eps) ** t / 2
            for win in windows:
                v = p_t_psi(win, t, eps)
                flipped = win.copy()
                flipped[0] ^= 1  # x_{-t}
                vf = p_t_psi(flipped, t, eps)
                worst_ratio = max(worst_ratio, abs(v) / bound)
                key = f"eps={eps},t={t}"
                per_t[key] = max(per_t.get(key, 0.0), abs(v) / bound)
                max_flip_err = max(max_flip_err, abs(v + vf))
                count += 1
                if len(out["rows"]) < 60:
                    out["rows"].append({"eps": eps, "t": t, "window": "".join(map(str, win)), "value": v})
    out["checked_windows"] = count
    out["max_ratio_per_eps_t"] = per_t
    out["max_abs_over_bound"] = worst_ratio
    out["max_flip_antisymmetry_error"] = max_flip_err
    out["pass"] = worst_ratio <= 1 + 1e-9 and max_flip_err <= 1e-9
    return out


# ---------- C2: telescoping identity along the singleton orbit ----------

def evolve(row: dict[int, int], lo: int, hi: int) -> tuple[dict[int, int], int, int]:
    new = {}
    for i in range(lo - 1, hi + 2):
        new[i] = rule30_bits(row.get(i - 1, 0), row.get(i, 0), row.get(i + 1, 0))
    return new, lo - 1, hi + 1


def c2(eps: float = 0.25, K: int = 7, T: int = 120) -> dict:
    def G(row: dict[int, int]) -> float:
        return sum(p_t_psi([row.get(i, 0) for i in range(-t, t + 1)], t, eps) for t in range(K))

    rows = [{0: 1}]
    lo = hi = 0
    for _ in range(T):
        r, lo, hi = evolve(rows[-1], lo, hi)
        rows.append(r)
    Gv = [G(r) for r in rows]
    psi = [r.get(0, 0) - 0.5 for r in rows[:T]]
    R = [psi[t] + Gv[t + 1] - Gv[t] for t in range(T)]
    lhs = sum(psi) / T - sum(R) / T
    rhs = (Gv[0] - Gv[T]) / T
    zero_row = {}
    R0 = (0 - 0.5) + G(zero_row) - G(zero_row)
    tail_bound = (1 - 2 * eps) ** K / (4 * eps)
    return {
        "eps": eps, "K": K, "T": T,
        "avg_psi": sum(psi) / T, "avg_R": sum(R) / T,
        "lhs_minus_rhs": lhs - rhs,
        "G_trunc_sup_bound_all_K": 1 / (4 * eps),
        "G_tail_bound_beyond_K": tail_bound,
        "R_at_zero_row": R0,
        "pass": abs(lhs - rhs) < 1e-12 and R0 == -0.5,
    }


# ---------- C3: Bernoulli(eps) = N_eps(delta_0) defect and bias ----------

def bern_defect(eps: Fraction, L: int) -> dict:
    # nu on window of length L; F_* nu on length L from L+2 inputs.
    def prob(word):
        k = sum(word)
        return eps ** k * (1 - eps) ** (len(word) - k)

    push = {}
    for inp in product((0, 1), repeat=L + 2):
        out = tuple(rule30_bits(inp[j], inp[j + 1], inp[j + 2]) for j in range(L))
        push[out] = push.get(out, 0) + prob(inp)
    # all cylinders of every length m <= L (contiguous windows: marginalize the
    # length-L window by summing over the trailing bits, translation invariance of
    # both laws makes the position irrelevant)
    sup = Fraction(0)
    for m in range(1, L + 1):
        for w in product((0, 1), repeat=m):
            pf = sum(v for o, v in push.items() if o[:m] == w)
            d = abs(pf - prob(w))
            if d > sup:
                sup = d
    tv = sum(abs(push.get(w, 0) - prob(w)) for w in product((0, 1), repeat=L)) / 2
    return {"sup_cyl": sup, "tv": tv}


def c3() -> dict:
    rows = []
    ok = True
    for eps in (Fraction(1, 10), Fraction(1, 20), Fraction(1, 100), Fraction(1, 1000)):
        for L in (1, 2, 4, 6, 8):
            d = bern_defect(eps, L)
            bias = eps - Fraction(1, 2)
            bound = (2 * L + 2) * eps
            ok &= d["tv"] <= bound and d["sup_cyl"] <= d["tv"]
            rows.append({
                "eps": str(eps), "L": L,
                "sup_cylinder_defect": float(d["sup_cyl"]),
                "sup_cylinder_defect_exact": str(d["sup_cyl"]),
                "tv_defect": float(d["tv"]),
                "tv_over_L_eps": float(d["tv"] / (L * eps)),
                "bound_(2L+2)eps": float(bound),
                "bias": float(bias),
            })
    return {"rows": rows, "pass": ok}


# ---------- C4: noisy mixture control ----------

def q0_mix(eps: Fraction, w: list[int]) -> Fraction:
    n, k = len(w), sum(w)
    B = eps ** k * (1 - eps) ** (n - k)
    U = Fraction(1, 2 ** n)
    return (Fraction(1, 2) * eps * B + Fraction(1, 4) * U) / (Fraction(1, 2) * B + Fraction(1, 2) * U)


def c4() -> dict:
    rows = []
    ok = True
    for eps in (Fraction(1, 10), Fraction(1, 4)):
        for u in ([], [1], [0, 1, 1], [1, 1, 1, 1, 0, 1]):
            for n_ext in (50, 200, 400):
                wa = u + [0] * n_ext
                wb = u + [0, 1] * (n_ext // 2)
                qa, qb = q0_mix(eps, wa), q0_mix(eps, wb)
                osc = abs(qb - qa)
                rows.append({"eps": str(eps), "prefix": "".join(map(str, u)), "ext": n_ext,
                             "q_zero_ext": float(qa), "q_alt_ext": float(qb), "osc": float(osc)})
                if n_ext == 400:
                    ok &= float(osc) > float(Fraction(1, 2) - eps) - 1e-6
    return {"rows": rows, "pass": ok,
            "note": "q0 on [u 0^n] -> eps and on [u (01)^n] -> 1/2 for every prefix u"}


# ---------- C5: left-edge geometry and minimal transport depth ----------

def c5() -> dict:
    rng = random.Random(7)
    edge_ok = True
    for _ in range(30):
        A0 = rng.randint(-5, 5)
        W = rng.randint(0, 12)
        row = {A0: 1}
        for j in range(1, W + 1):
            row[A0 + j] = rng.randint(0, 1)
        lo, hi = A0, A0 + W
        for r in range(1, 200):
            row, lo, hi = evolve(row, lo, hi)
            left = min(i for i, b in row.items() if b)
            edge_ok &= left == A0 - r
    # singleton: minimal s with F^{t-s} a zero on sites i-s+1..i-s+M
    rows_sing = [{0: 1}]
    lo = hi = 0
    for _ in range(80):
        r, lo, hi = evolve(rows_sing[-1], lo, hi)
        rows_sing.append(r)
    formula_ok = True
    checked = 0
    earlier = 0
    for t in range(0, 60):
        for i in range(-30, 1):
            for M in range(1, 21):
                smin = None
                for s in range(0, t + 1):
                    row = rows_sing[t - s]
                    if all(row.get(j, 0) == 0 for j in range(i - s + 1, i - s + M + 1)):
                        smin = s
                        break
                need = max(0, -(-(i + M + t + 1) // 2))  # vacuum depth, A0=0
                vac = need if need <= t else None
                # the vacuum window is all zero, so the actual depth is never larger
                formula_ok &= smin is not None and vac is not None and smin <= vac or vac is None
                if smin is not None and (vac is None or smin < vac):
                    earlier += 1
                checked += 1
    return {"left_edge_moves_one_per_step": edge_ok,
            "actual_depth_le_vacuum_depth_ceil((i+M+t-A0+1)/2)": formula_ok,
            "triples_checked": checked,
            "triples_with_earlier_internal_zero_run": earlier,
            "pass": edge_ok and formula_ok}


def main() -> None:
    res = {"C1": c1(), "C2": c2(), "C3": c3(), "C4": c4(), "C5": c5()}
    res["all_pass"] = all(res[k]["pass"] for k in ("C1", "C2", "C3", "C4", "C5"))
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: (v["pass"] if isinstance(v, dict) else v) for k, v in res.items()}))
    print("C1 max |P^t psi|/bound", res["C1"]["max_abs_over_bound"], "flip err", res["C1"]["max_flip_antisymmetry_error"])
    print("C2", {k: res["C2"][k] for k in ("avg_psi", "avg_R", "lhs_minus_rhs")})
    for r in res["C3"]["rows"]:
        if r["L"] in (1, 8):
            print("C3", r["eps"], r["L"], r["sup_cylinder_defect"], r["tv_defect"], r["tv_over_L_eps"], r["bias"])


if __name__ == "__main__":
    main()
