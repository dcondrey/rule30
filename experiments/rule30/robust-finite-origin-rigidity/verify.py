"""Independent verifier for RESULTS.md; recomputes from scratch and checks results.json.

Writes verification.json (status, sha256 of RESULTS.md and each artifact).
Corrupted-input controls must FAIL for status to be "verified".
    uv run --no-project python experiments/rule30/robust-finite-origin-rigidity/verify.py
"""

from __future__ import annotations

import hashlib
import json
import random
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = ["RESULTS.md", "SCOPE.md", "compute.py", "results.json", "verify.py"]


def f30(l, c, r):
    return l ^ (c | r)


# ---- C1 by explicit enumeration of every light-cone noise bit ----

def exact_mean_sign(window, t, eps):
    """E[(-1)^{x_0^{(t)}}] for noisy Rule 30, window = x_{-t..t}, by enumerating
    noise at time r=1..t on sites |k|<=t-r (all bits that can reach site 0)."""
    sites = [(r, k) for r in range(1, t + 1) for k in range(-(t - r), t - r + 1)]
    total = Fraction(0)
    for bits in product((0, 1), repeat=len(sites)):
        noise = dict(zip(sites, bits))
        w = {k: window[k + t] for k in range(-t, t + 1)}
        for r in range(1, t + 1):
            w = {k: f30(w[k - 1], w[k], w[k + 1]) ^ noise[(r, k)] for k in range(-(t - r), t - r + 1)}
        k1 = sum(bits)
        p = eps ** k1 * (1 - eps) ** (len(bits) - k1)
        total += p * (1 if w[0] == 0 else -1)
    return total


def check_c1(saved, bound_shift=0, tamper=0.0):
    ok = True
    for row in saved["rows"]:
        t = row["t"]
        if t > 3:
            continue
        eps = Fraction(row["eps"]).limit_denominator(100)
        win = [int(c) for c in row["window"]]
        m = exact_mean_sign(win, t, eps)
        val = float(-m / 2)  # P^t psi = E[x_0]-1/2 = -E[(-1)^x0]/2
        ok &= abs(val - (row["value"] + tamper)) < 1e-12
        ok &= abs(m) <= (1 - 2 * eps) ** (t + bound_shift)
        flipped = win.copy()
        flipped[0] ^= 1
        ok &= exact_mean_sign(flipped, t, eps) == -m
    # extra t=4 windows
    rng = random.Random(1)
    for _ in range(3):
        eps = Fraction(1, 4)
        win = [rng.randint(0, 1) for _ in range(9)]
        m = exact_mean_sign(win, 4, eps)
        ok &= abs(m) <= (1 - 2 * eps) ** (4 + bound_shift)
    return bool(ok)


# ---- C2: telescoping for an arbitrary bounded local G ----

def check_c2(saved):
    rng = random.Random(3)
    table = {k: rng.uniform(-5, 5) for k in range(1 << 7)}

    def G(row):
        return table[sum(row.get(i, 0) << (i + 3) for i in range(-3, 4))]

    rows = [{0: 1}]
    for _ in range(200):
        prev = rows[-1]
        lo, hi = min(prev), max(prev)
        rows.append({i: f30(prev.get(i - 1, 0), prev.get(i, 0), prev.get(i + 1, 0)) for i in range(lo - 1, hi + 2)})
    T = 200
    psi = [r.get(0, 0) - 0.5 for r in rows[:T]]
    R = [psi[t] + G(rows[t + 1]) - G(rows[t]) for t in range(T)]
    ok = abs((sum(psi) - sum(R)) / T - (G(rows[0]) - G(rows[T])) / T) < 1e-12
    ok &= abs(saved["lhs_minus_rhs"]) < 1e-12 and saved["R_at_zero_row"] == -0.5
    ok &= abs(saved["G_trunc_sup_bound_all_K"] - 1 / (4 * saved["eps"])) < 1e-15
    return bool(ok)


# ---- C3: Bernoulli defect ----

def check_c3(saved, claimed_factor=Fraction(2)):
    ok = True
    for row in saved["rows"]:
        eps = Fraction(row["eps"])
        L = row["L"]
        closed = (2 * eps - eps ** 2) * (1 - 2 * eps)
        ok &= Fraction(row["sup_cylinder_defect_exact"]) == closed
        ok &= row["tv_defect"] <= float(claimed_factor * (L + 1) * eps) + 1e-15
        if L <= 4:
            # independent enumeration: output distribution on L sites
            dist = {}
            for inp in product((0, 1), repeat=L + 2):
                p = Fraction(1)
                for b in inp:
                    p *= eps if b else 1 - eps
                out = tuple(f30(*inp[j:j + 3]) for j in range(L))
                dist[out] = dist.get(out, 0) + p
            tv = Fraction(0)
            for w in product((0, 1), repeat=L):
                pw = Fraction(1)
                for b in w:
                    pw *= eps if b else 1 - eps
                tv += abs(dist.get(w, 0) - pw)
            ok &= abs(float(tv / 2) - row["tv_defect"]) < 1e-12
        ok &= abs(row["bias"] - float(eps - Fraction(1, 2))) < 1e-15
    return bool(ok)


# ---- C4: mixture cylinder ratios from explicit masses ----

def check_c4(saved, use_mixture=True):
    ok = True
    for eps in (Fraction(1, 10), Fraction(1, 4)):
        for u in ([], [1], [0, 1, 1]):
            def mass(word):
                k = sum(word)
                b = eps ** k * (1 - eps) ** (len(word) - k)
                if not use_mixture:
                    return b
                return (b + Fraction(1, 2 ** len(word))) / 2

            wa = u + [0] * 300
            wb = u + [0, 1] * 150
            qa = mass([1] + wa) / mass(wa)
            qb = mass([1] + wb) / mass(wb)
            ok &= abs(qb - qa) > Fraction(1, 2) - eps - Fraction(1, 10 ** 6)
    ok &= all(r["osc"] > float(Fraction(1, 2) - Fraction(r["eps"])) - 1e-6 for r in saved["rows"] if r["ext"] == 400)
    return bool(ok)


# ---- C5: left edge ----

def check_c5(saved):
    rng = random.Random(11)
    ok = True
    for _ in range(20):
        A0 = rng.randint(-3, 3)
        row = {A0: 1, **{A0 + j: rng.randint(0, 1) for j in range(1, 9)}}
        for r in range(1, 150):
            lo, hi = min(row), max(row)
            row = {i: f30(row.get(i - 1, 0), row.get(i, 0), row.get(i + 1, 0)) for i in range(lo - 1, hi + 2)}
            ok &= min(i for i, b in row.items() if b) == A0 - r
    # recompute: actual zero-prefix depth never exceeds the vacuum depth
    rows = [{0: 1}]
    for _ in range(70):
        prev = rows[-1]
        lo, hi = min(prev), max(prev)
        rows.append({i: f30(prev.get(i - 1, 0), prev.get(i, 0), prev.get(i + 1, 0)) for i in range(lo - 1, hi + 2)})
    n = earlier = 0
    for t in range(60):
        for i in range(-30, 1):
            for M in range(1, 21):
                vac = -((-(i + M + t + 1)) // 2)
                vac = max(vac, 0)
                actual = next((s for s in range(t + 1)
                               if not any(rows[t - s].get(j, 0) for j in range(i - s + 1, i - s + M + 1))), None)
                if vac <= t:
                    ok &= actual is not None and actual <= vac
                    # the vacuum window itself is all zero
                    ok &= not any(rows[t - vac].get(j, 0) for j in range(i - vac + 1, i - vac + M + 1))
                if actual is not None and (vac > t or actual < vac):
                    earlier += 1
                n += 1
    ok &= n == saved["triples_checked"] == 37200
    ok &= earlier == saved["triples_with_earlier_internal_zero_run"]
    return bool(ok)


def main():
    res = json.loads((HERE / "results.json").read_text())
    checks = {
        "C1": check_c1(res["C1"]),
        "C2": check_c2(res["C2"]),
        "C3": check_c3(res["C3"]),
        "C4": check_c4(res["C4"]),
        "C5": check_c5(res["C5"]),
    }
    controls = {
        "tightened_decay_bound_(1-2eps)^(t+1)": check_c1(res["C1"], bound_shift=1),
        "perturbed_saved_C1_value": check_c1(res["C1"], tamper=1e-3),
        "C3_defect_claimed_below_(L+1)eps/5": check_c3(res["C3"], claimed_factor=Fraction(1, 5)),
        "C4_product_law_in_place_of_mixture": check_c4(res["C4"], use_mixture=False),
    }
    status = "verified" if all(checks.values()) and not any(controls.values()) else "FAILED"
    out = {
        "status": status,
        "checks": checks,
        "corrupted_controls_passed_(must_be_false)": controls,
        "sha256": {a: hashlib.sha256((HERE / a).read_bytes()).hexdigest() for a in ART},
    }
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    raise SystemExit(0 if status == "verified" else 1)


if __name__ == "__main__":
    main()
