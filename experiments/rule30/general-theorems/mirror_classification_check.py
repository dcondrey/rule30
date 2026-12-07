"""Finite-case checker for Theorem A of RESULTS-general-theorems-linear-mirror-and-moving-observers.md.

Rule: L(x)_j = beta x_(j-1) + alpha x_j + gamma x_(j+1) over GF(p), beta*gamma != 0, finitely supported row a,
observed cell k. Theorem A predicts: the trace t -> x_k(t) is eventually periodic iff
    a_(k-n) = -(gamma/beta)^n a_(k+n) for every n >= 1   and   2 a_k = 0,
and then the trace is exactly a_k alpha^t (characteristic 2) or identically zero (odd characteristic).

This script enumerates every row supported on [-4, 4] (2^9 rows over GF(2), 3^9 over GF(3)), for each listed
rule and observer, computes the observed trace to a horizon H, and decides "eventually periodic with some
period <= PMAX from an onset <= T0" by comparing the trace with its shifts. It confirms that the rows found
periodic are exactly the rows satisfying the predicted condition and that their traces equal the predicted
closed form. A row the theorem calls aperiodic is only checked to have no period <= PMAX after onset T0 over
the horizon; this is a finite consistency check, not a proof.

The corollary section evolves the lone seed under Rule 30 to time T (2 <= T <= 32), checks the edge identities
(left edge reads 1,1,0 inward; right edge reads 1, T mod 2, T mod 2 inward), confirms the row is asymmetric
about every cell, then continues the row under Rule 90 and Rule 150 and checks every observer in [-3, 3] is
not periodic within the bounds. The switch times T = 0 and T = 1 (symmetric rows) are included as controls
and must come out periodic with the predicted trace.

Usage: uv run --offline --no-project python mirror_classification_check.py [H] [T0] [PMAX]
Writes mirror_classification_check.json beside the script.
"""
import itertools
import json
import os
import sys
import time

H = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
T0 = int(sys.argv[2]) if len(sys.argv) > 2 else 512
PMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 128
RADIUS = 4
HERE = os.path.dirname(os.path.abspath(__file__))


def propagator(p, beta, alpha, gamma, nmax, H):
    """G[n][t] = coefficient of z^n in (beta z + alpha + gamma/z)^t mod p, for |n| <= nmax, 0 <= t <= H."""
    width = 2 * H + 1
    row = [0] * width
    row[H] = 1
    G = {n: [0] * (H + 1) for n in range(-nmax, nmax + 1)}
    for t in range(H + 1):
        for n in range(-nmax, nmax + 1):
            G[n][t] = row[H + n]
        if t == H:
            break
        lo, hi = max(0, H - t - 1), min(width - 1, H + t + 1)
        new = [0] * width
        for j in range(lo, hi + 1):
            new[j] = (beta * row[j - 1] + alpha * row[j] + gamma * row[j + 1]) % p if 0 < j < width - 1 else 0
        row = new
    return G


def planes_of(trace, p):
    """Bit-planes: plane v (1 <= v < p) has bit t set iff trace[t] == v."""
    out = []
    for v in range(1, p):
        acc = 0
        for t, c in enumerate(trace):
            if c == v:
                acc |= 1 << t
        out.append(acc)
    return out


def add_planes(x, y, p):
    if p == 2:
        return [x[0] ^ y[0]]
    assert p == 3
    x1, x2 = x
    y1, y2 = y
    nx = ~(x1 | x2)
    ny = ~(y1 | y2)
    z1 = (x1 & ny) | (y1 & nx) | (x2 & y2)
    z2 = (x2 & ny) | (y2 & nx) | (x1 & y1)
    return [z1, z2]


def scale_planes(x, c, p):
    if c % p == 0:
        return [0] * (p - 1)
    if p == 2 or c % p == 1:
        return list(x)
    assert p == 3 and c % p == 2
    return [x[1], x[0]]


def periods(planes, H, T0, PMAX):
    """Periods P <= PMAX such that every plane is P-periodic on [T0, H]."""
    found = []
    for P in range(1, PMAX + 1):
        n = H + 1 - T0 - P
        mask = (1 << n) - 1
        if all((((b >> T0) ^ (b >> (T0 + P))) & mask) == 0 for b in planes):
            found.append(P)
    return found


def predicted_condition(a, k, p, beta, gamma, radius):
    ratio = (gamma * pow(beta, -1, p)) % p
    if (2 * a.get(k, 0)) % p != 0:
        return False
    for n in range(1, 2 * radius + 1):
        if (a.get(k - n, 0) + pow(ratio, n, p) * a.get(k + n, 0)) % p != 0:
            return False
    return True


def predicted_trace_planes(a, k, p, alpha, H):
    if p % 2 == 1:
        return [0] * (p - 1)
    ak = a.get(k, 0) % p
    return planes_of([(ak * pow(alpha, t, p)) % p if t else ak for t in range(H + 1)], p)


def enumerate_rule(p, beta, alpha, gamma, observers):
    nmax = RADIUS + max(abs(k) for k in observers)
    G = propagator(p, beta, alpha, gamma, nmax, H)
    Gp = {n: planes_of(G[n], p) for n in G}
    results = {}
    for k in observers:
        n_rows = n_pred = n_found = n_match = 0
        mismatches = []
        for coeffs in itertools.product(range(p), repeat=2 * RADIUS + 1):
            a = {j: c for j, c in zip(range(-RADIUS, RADIUS + 1), coeffs) if c}
            n_rows += 1
            planes = [0] * (p - 1)
            for j, c in a.items():
                planes = add_planes(planes, scale_planes(Gp[k - j], c, p), p)
            per = periods(planes, H, T0, PMAX)
            pred = predicted_condition(a, k, p, beta, gamma, RADIUS)
            found = bool(per)
            n_pred += pred
            n_found += found
            if pred != found:
                mismatches.append(dict(row=coeffs, predicted=pred, periods=per[:4]))
            if pred and found:
                n_match += planes == predicted_trace_planes(a, k, p, alpha, H)
        results[str(k)] = dict(rows=n_rows, predicted_periodic=n_pred, found_periodic=n_found,
                               closed_form_matches=n_match, mismatches=mismatches[:10])
        print(f"GF({p}) beta={beta} alpha={alpha} gamma={gamma} k={k}: rows {n_rows}, predicted periodic "
              f"{n_pred}, found periodic {n_found}, closed form {n_match}, mismatches {len(mismatches)}",
              flush=True)
        assert not mismatches and n_match == n_pred
    return results


# --- Rule 30 corollary ---------------------------------------------------------------------------
def rule30_rows(T):
    x = {0: 1}
    out = [dict(x)]
    for _ in range(T):
        lo, hi = min(x) - 1, max(x) + 1
        x = {j: 1 for j in range(lo, hi + 1) if x.get(j - 1, 0) ^ (x.get(j, 0) | x.get(j + 1, 0))}
        out.append(dict(x))
    return out


def gf2_trace(seed, alpha, k, H):
    """Trace of cell k under x_(j-1) + alpha x_j + x_(j+1) over GF(2) from a finite seed, as an int."""
    lo = min(seed)
    x = 0
    for j, v in seed.items():
        if v:
            x |= 1 << (j - lo)
    # cell j lives at bit j - lo + t after t steps (the row is re-based one site left per step)
    acc = 0
    for t in range(H + 1):
        bit = k - lo + t
        if bit >= 0 and (x >> bit) & 1:
            acc |= 1 << t
        x = ((x << 2) ^ x ^ ((x << 1) if alpha else 0))  # new bit b = old (b-2) + alpha old (b-1) + old b
    return acc


def corollary():
    rows = rule30_rows(32)
    out = {}
    for T in range(0, 33):
        r = rows[T]
        lo, hi = min(r), max(r)
        left = [r.get(lo + i, 0) for i in range(3)]
        right = [r.get(hi - i, 0) for i in range(3)]
        edge_ok = (T < 2) or (left == [1, 1, 0] and right == [1, T % 2, T % 2])
        sym_cells = [k for k in range(lo, hi + 1) if all(r.get(k + n, 0) == r.get(k - n, 0) for n in range(1, hi - lo + 1))]
        per = {}
        for alpha in (0, 1):
            for k in range(-3, 4):
                tr = gf2_trace(r, alpha, k, H)
                per[f"rule{150 if alpha else 90}_k{k}"] = periods([tr], H, T0, PMAX)[:3]
        any_periodic = any(per.values())
        out[str(T)] = dict(support=[lo, hi], left_edge=left, right_edge=right, edge_identity=edge_ok,
                           symmetric_about=sym_cells, periodic_observers={k: v for k, v in per.items() if v})
        if T >= 2:
            assert edge_ok and not sym_cells and not any_periodic, (T, sym_cells, per)
        else:
            assert sym_cells == [0] and 1 in per["rule150_k0"] and 1 in per["rule90_k0"]
            assert [k for k, v in per.items() if v] == ["rule90_k0", "rule150_k0"]
        print(f"Rule 30 row at T={T}: support {[lo, hi]}, edges {left}/{right}, symmetric about {sym_cells}, "
              f"periodic hybrid observers {[k for k, v in per.items() if v]}", flush=True)
    return out


def left_finite_example():
    """Rule 90 on the left-finite row with ones at every odd j >= 1 (and nothing else) is the lone seed
    at time 1, so its centre is 0, 1, 0, 0, ...: eventually periodic although the row is not symmetric
    about 0. Simulated exactly inside the light cone of a wide window."""
    W = 64
    row = [0] * (3 * W)
    for j in range(1, 2 * W, 2):
        row[W + j] = 1
    centre = []
    for t in range(W // 2):
        centre.append(row[W])
        row = [(row[j - 1] ^ row[j + 1]) if 0 < j < 3 * W - 1 else 0 for j in range(3 * W)]
    return centre


if __name__ == "__main__":
    t_start = time.time()
    receipt = dict(H=H, T0=T0, PMAX=PMAX, radius=RADIUS, rules={})
    cases = [(2, 1, 0, 1, [0, 1, 3]), (2, 1, 1, 1, [0, 1, 3]),
             (3, 1, 0, 1, [0, 2]), (3, 1, 1, 1, [0, 2]), (3, 1, 2, 1, [0]), (3, 1, 0, 2, [0, 1]), (3, 1, 1, 2, [0])]
    for p, beta, alpha, gamma, observers in cases:
        receipt["rules"][f"GF({p}) beta={beta} alpha={alpha} gamma={gamma}"] = enumerate_rule(p, beta, alpha, gamma, observers)
    receipt["rule30_hybrids"] = corollary()
    lf = left_finite_example()
    assert lf[:8] == [0, 1, 0, 0, 0, 0, 0, 0] and not any(lf[2:])
    receipt["left_finite_rule90_odd_ones_centre"] = lf[:16]
    receipt["seconds"] = round(time.time() - t_start, 1)
    with open(os.path.join(HERE, "mirror_classification_check.json"), "w") as fh:
        json.dump(receipt, fh, indent=1)
    print("all checks passed in", receipt["seconds"], "s")
