"""Independent verifier for RESULTS.md in this directory.

Re-derives, with implementations separate from the producing scripts:
  * the Z census for r<=10 (per-r N_max, prefix counts, (C) violations,
    max per-guard excess, every post-synchronization repeat edge) using the
    polynomial scan of experiments/rule30/fixed_origin_history_count.py;
  * the Z merge 201,211,220,221,230,231 -> 2103;
  * the suffix-fibre counts and column-1 constancy for n<=12 (list-based CA);
  * every refill-flux certificate: y^T Phi = 0 and y^T eps != 0, with Phi and
    eps rebuilt from an independent numpy uint8 Rule 30 orbit.
Corrupted-input controls (must fail): a perturbed certificate weight and an
altered post-synchronization G. Writes verification.json.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LS = (0, 1, 2, 4, 8, 16, 32)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_poly():
    spec = importlib.util.spec_from_file_location("ebb_fohc", EXP / "fixed_origin_history_count.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.polynomial_step


def z_recount(r, pstep):
    G = {}
    ends = {}
    nmax = 0
    for tail in product(range(4), repeat=r - 1):
        for first in (2, 3):
            w = (first,) + tail
            tape = ""
            for _ in range(200):
                res = pstep(w)
                if res is None:
                    break
                w, s = res
                tape += str(s)
                G[tape] = G.get(tape, 0) + 1
                if len(tape) >= r:
                    ends.setdefault(tape, set()).add(w)
            else:
                raise AssertionError("cap")
            nmax = max(nmax, len(tape))
    return G, ends, nmax


def check_census(census, pstep, rmax=10):
    errors = []
    by_r = {row["r"]: row for row in census["per_r"]}
    edges = {(e["r"], e["tape"]): e for e in census["post_sync_repeat_edges"]}
    for r in range(1, rmax + 1):
        G, ends, nmax = z_recount(r, pstep)
        M = 2 * r - 1
        row = by_r[r]
        if row["N_max"] != nmax or row["accepted_prefixes"] != len(G):
            errors.append(("census", r))
        viol = sum(1 for t, g in G.items()
                   if M - math.log2(g) - sum(t[i] == t[i + 1] for i in range(len(t) - 1)) < -1e-12)
        if viol != row["C_violations"]:
            errors.append(("C", r))
        mx = max(math.log2(g) + len(t) - M for t, g in G.items())
        if abs(mx - row["max_per_guard_excess_E"]) > 1e-9:
            errors.append(("E", r))
        for t, e in ends.items():
            if len(e) != 1:
                errors.append(("sync", r, t))
        mine = set()
        for t, g in G.items():
            if len(t) >= 2 and t[-1] == t[-2] and len(t) - 1 >= r:
                mine.add((r, t))
                e = edges.get((r, t))
                if e is None or e["G"] != g or G[t[:-1]] != g:
                    errors.append(("edge", r, t))
        if mine != {k for k in edges if k[0] == r}:
            errors.append(("edge-set", r))
    # the Z merge used in the intertwining obstruction
    for w in ("201", "211", "220", "221", "230", "231"):
        res = pstep(tuple(int(c) for c in w))
        if res is None or res[1] != 0 or "".join(map(str, res[0])) != "2103":
            errors.append(("merge", w))
    return errors


def ca_step(row):
    n = len(row)
    return [row[i - 1] ^ (row[i] | row[i + 1]) if 0 < i < n - 1 else 0 for i in range(n)]


def check_fibre(nmax=12):
    errors, W, O = [], 2 * nmax + 40, nmax + 20
    seed = [[0] * W]
    seed[0][O] = 1
    for _ in range(nmax + 1):
        seed.append(ca_step(seed[-1]))
    classes = 0
    for n in range(2, nmax + 1):
        for h in range(n + 1):
            m, Nf = n - h, max(0, n - 2 * h - 1)
            free = list(range(-m + 1, -h)) if m > 0 else []
            trajs = []
            for bits in product((0, 1), repeat=len(free)):
                z = list(seed[m])
                for i, b in zip(free, bits):
                    z[O + i] = b
                y = z
                for _ in range(h):
                    y = ca_step(y)
                if y[O:] != seed[n][O:]:
                    errors.append(("suffix", n, h))
                cen, col = [], [y[O + 1]]
                for _ in range(Nf + 1):
                    y = ca_step(y)
                    cen.append(y[O])
                    col.append(y[O + 1])
                trajs.append((tuple(cen), tuple(col)))
            if len(trajs) != 2 ** Nf:
                errors.append(("count", n, h))
            for k in range(Nf + 1):
                cl = {}
                for c, col in trajs:
                    cl.setdefault(c[:k], set()).add(col[: k + 1])
                if len(cl) != 2 ** k or any(len(v) != 1 for v in cl.values()):
                    errors.append(("blind", n, h, k))
                classes += len(cl)
    return errors, classes


def np_orbit(T, pad):
    W = 2 * (T + pad) + 3
    O = T + pad + 1
    rows = np.zeros((T, W), dtype=np.uint8)
    rows[0, O] = 1
    for t in range(1, T):
        x = rows[t - 1]
        rows[t, 1:-1] = x[:-2] ^ (x[1:-1] | x[2:])
    return rows, O


def row_feats(rows, O, s):
    x = rows[s].astype(np.int64)
    y = rows[s - 1].astype(np.int64) if s > 0 else np.zeros_like(x)
    R = x[O:]
    i = np.arange(len(R))
    P = int(R[i % 4 == 1].sum() - R[i % 4 == 3].sum())
    xp1 = np.append(R[1:], 0)
    xp2 = np.append(R[2:], [0, 0])
    q = 2 * R * (xp1 | xp2) + xp1 * xp2
    K = int(q[i % 4 == 0].sum() - q[i % 4 == 2].sum())
    V = x[1:] * (1 - x[:-1])  # V_i at index i-1+1 -> position (index+1)-O
    Vr = V[O - 1:]  # positions 0..
    H = x[:-1] * x[1:]  # H_i at index i
    Hr = H[O:]
    b = (y[:-3] == 1) & (y[1:-2] == 0) & (y[2:-1] == 0) & (y[3:] == 0)
    mm = (y[:-3] == 0) & (y[1:-2] == 1) & (y[2:-1] == 0) & (y[3:] == 0)
    Br = b[O - 1:].astype(np.int64)  # B_i uses y_(i-1..i+2); index i-1
    Mr = mm[O - 1:].astype(np.int64)
    out = {"c": int(x[O]), "P": P, "K": K, "V0": int(Vr[0])}
    for L in list(LS) + ["+"]:
        n = len(Vr) if L == "+" else L + 1
        out[f"R{L}"] = int(Vr[:n].sum())
        out[f"D{L}"] = int(Br[:n].sum() - Mr[:n].sum())
        out[f"H{L}"] = 0 if L == "+" else int(Hr[L])
    return out


def check_certs(results, p):
    errors = []
    certs = results["left_kernel_certificate"]
    tmax = max(t for c in certs for t, _ in c["times_and_weights"]) + p + 4
    rows, O = np_orbit(tmax + 2, 40)
    cache = {}

    class _F:
        def __getitem__(self, s):
            if s not in cache:
                cache[s] = row_feats(rows, O, s)
            return cache[s]

    F = _F()

    def frow(t):
        out = []
        for k in (0, 1, p, p + 1):
            s = t + k
            g, f, h = F[s], F[s - 1], F[s + 1]
            for L in list(LS) + ["+"]:
                out.append(2 * (g["V0"] + g[f"H{L}"] + g[f"D{L}"]) - 1)
                out.append(g[f"R{L}"] - f[f"R{L}"])
            out.extend([g["c"], h["P"] - g["P"], g["K"]])
        return out + [1]

    def lr(t):
        d = rows[t] ^ rows[t + p]
        left = np.nonzero(d[:O][::-1])[0]
        return int(left[0]) + 1, int(d[O + 1])

    def eps(t):
        l0, _ = lr(t)
        l1, _ = lr(t + 1)
        _, d1 = lr(t)
        g = (1 - int(rows[t, O])) * d1
        return g * l1 - (l1 - l0 + 1)

    for c in certs:
        tw = c["times_and_weights"]
        acc = [0] * 77
        e = 0
        for t, w in tw:
            fr = frow(t)
            acc = [a + w * v for a, v in zip(acc, fr)]
            e += w * eps(t)
        if any(acc) or e == 0 or e != c["y_dot_eps"]:
            errors.append(("cert", p, c["window_start"]))
    return errors, frow, eps


def main():
    census = json.loads((HERE / "z_census.json").read_text())
    pstep = load_poly()
    report = {"date": "2026-09-29", "checks": {}, "controls": {}}
    report["checks"]["census_r_le_10"] = check_census(census, pstep)
    ferr, ncls = check_fibre()
    report["checks"]["fibre_n_le_12"] = ferr
    report["fibre_classes_checked"] = ncls
    for p in (1, 2, 4):
        res = json.loads((HERE / f"refill_flux_p{p}.json").read_text())
        err, _, _ = check_certs(res, p)
        report["checks"][f"certificates_p{p}"] = err
    # corrupted controls, fed through the same check functions -> must fail
    res2 = json.loads((HERE / "refill_flux_p2.json").read_text())
    res2["left_kernel_certificate"] = res2["left_kernel_certificate"][:1]
    res2["left_kernel_certificate"][0]["times_and_weights"][0][1] += 1
    err_bad, _, _ = check_certs(res2, 2)
    report["controls"]["perturbed_weight_detected"] = bool(err_bad)
    bad = json.loads(json.dumps(census))
    bad["post_sync_repeat_edges"][0]["G"] += 1
    report["controls"]["altered_G_detected"] = bool(check_census(bad, pstep, rmax=5))
    ok = all(not v for v in report["checks"].values()) and all(report["controls"].values())
    report["status"] = "PASS" if ok else "FAIL"
    files = ["RESULTS.md", "SCOPE.md", "z_census.json", "fibre_blind.json",
             "refill_flux_p1.json", "refill_flux_p2.json", "refill_flux_p4.json",
             "z_census.py", "fibre_blind.py", "refill_flux.py", "verify.py"]
    report["sha256"] = {f: sha(HERE / f) for f in files}
    (HERE / "verification.json").write_text(json.dumps(report, indent=1) + "\n")
    print(report["status"], report["checks"], report["controls"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
