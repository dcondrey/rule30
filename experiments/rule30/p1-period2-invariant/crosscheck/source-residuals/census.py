"""Full census: rho_c(W) for all binary W with |W| <= NMAX, then S_m(p), E(p), E13(p), horizon and lemma checks."""
from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from itertools import combinations

import numpy as np

SCR = "experiments/rule30/p1-period2-invariant/crosscheck/source-residuals"
sys.path.insert(0, SCR)
import kernel_np as K  # noqa: E402
from psi_kernel import Endpoint  # noqa: E402

NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20
PMAX_STATES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
t0 = time.time()

rho = {2: {}, 3: {}}
hc = {}
E = {}
E13 = {}
E13col = {}
E13diag = {}
states_kept = {}
col, diag = K.empty_state()
for n in range(1, NMAX + 1):
    col, diag = K.extend_level(col, diag)
    if n <= PMAX_STATES:
        E[n] = K.count_distinct_states(col, diag)
        E13[n] = K.count_distinct_states(*K.reduce_key(col, diag, "both"))
        E13col[n] = K.count_distinct_states(*K.reduce_key(col, diag, "col"))
        E13diag[n] = K.count_distinct_states(*K.reduce_key(col, diag, "diag"))
    if n <= 9 or n == 12:
        states_kept[n] = (col.copy(), diag.copy())
    cells, blocked, _ = K.forced_run(col, diag, n, 3)
    rho[2][n] = K.rho_from(cells, blocked, 2)
    rho[3][n] = K.rho_from(cells, blocked, 3)
    hc[n] = K.hardcore_ok(n)
    del cells, blocked
    print(f"level {n}: {1 << n} words, E={E.get(n)} E13={E13.get(n)} E13col={E13col.get(n)} E13diag={E13diag.get(n)} t={time.time() - t0:.1f}s", flush=True)
del col, diag

np.savez_compressed(f"{SCR}/rho_levels_{NMAX}.npz", **{f"r{c}_{n}": rho[c][n] for c in (2, 3) for n in rho[c]})


def signature_count(p, q, member_fn):
    blocks = []
    for l in range(1, q + 1):
        n = p + l
        mem = member_fn(n).reshape(1 << p, 1 << l).astype(np.uint8)
        blocks.append(mem)
    return K.count_distinct_rows_bits(np.hstack(blocks))


def sig_rows(p, q, member_fn):
    blocks = []
    for l in range(1, q + 1):
        n = p + l
        blocks.append(member_fn(n).reshape(1 << p, 1 << l).astype(np.uint8))
    return np.packbits(np.hstack(blocks), axis=1)


results = {"NMAX": NMAX, "E": E, "E13": E13, "E13col": E13col, "E13diag": E13diag, "table_q9": {}, "table_qmax": {}, "control": {}, "horizon_p8": {}, "horizon_S3_p11": {}}

print("\n== table at q=9 (doc setting) ==")
print(" p   E  E13 | S1c2 S1c3 S2c2 S2c3 S3c2 S3c3 | ctrl")
for p in range(4, 12):
    if p + 9 > NMAX:
        break
    row = {}
    for m in (1, 2, 3):
        for c in (2, 3):
            row[f"m{m}c{c}"] = signature_count(p, 9, lambda n, m=m, c=c: rho[c][n] >= m)
    ctrl = signature_count(p, 9, lambda n: hc[n])
    results["table_q9"][p] = row
    results["control"][p] = ctrl
    print(f"{p:2d} {E[p]:4d} {E13[p]:4d} | " + " ".join(f"{row[k]:4d}" for k in ("m1c2", "m1c3", "m2c2", "m2c3", "m3c2", "m3c3")) + f" | {ctrl}")

print("\n== table at the largest horizon available q = NMAX - p (sceptic check on shortfalls) ==")
print(" p   q  E13 | S1c2 S1c3 S2c2 S2c3 S3c2 S3c3")
for p in range(4, min(NMAX - 1, 16) + 1):
    q = min(NMAX - p, 14)
    if q < 1:
        break
    row = {}
    for m in (1, 2, 3):
        for c in (2, 3):
            row[f"m{m}c{c}"] = signature_count(p, q, lambda n, m=m, c=c: rho[c][n] >= m)
    results["table_qmax"][p] = {"q": q, **row}
    print(f"{p:2d} {q:3d} {E13.get(p, -1):4d} | " + " ".join(f"{row[k]:4d}" for k in ("m1c2", "m1c3", "m2c2", "m2c3", "m3c2", "m3c3")))

print("\n== kill conditions (pre-registration), p_max = 11, q = 9 ==")
for k in ("m1c2", "m1c3", "m2c2", "m2c3", "m3c2", "m3c3"):
    S = {p: results["table_q9"][p][k] for p in results["table_q9"]}
    if 11 in S:
        inc = S[11] > S[10]
        dbl = S[11] >= 2 * S[8]
        quarter = S[11] >= 0.25 * E[11]
        ratio = S[11] / E[11]
        print(f"{k}: S={[S[p] for p in range(4, 12)]} inc={inc} S11>=2*S8={dbl} S11>=E11/4={quarter} ratio={ratio:.4f} KILL={inc and dbl and quarter}")

print("\n== horizon check at p=8, c=2, m=1 ==")
for q in range(1, NMAX - 8 + 1):
    s = signature_count(8, q, lambda n: rho[2][n] >= 1)
    results["horizon_p8"][q] = s
    print(f"q={q:2d}: S_1(8)={s}")

print("\n== horizon check at p=11 for the shortfall languages (all m, c) ==")
for q in range(1, NMAX - 11 + 1):
    vals = {f"m{m}c{c}": signature_count(11, q, lambda n, m=m, c=c: rho[c][n] >= m) for m in (1, 2, 3) for c in (2, 3)}
    results["horizon_S3_p11"][q] = vals
    print(f"q={q:2d}: {vals}")

print("\n== raw pairs sharing a signature at p=8, q=max, c=2, m=1 ==")
qq = NMAX - 8
col8, diag8 = states_kept[8]
rows = sig_rows(8, qq, lambda n: rho[2][n] >= 1)
sig_to_states = defaultdict(set)
raw_key_of = {}
for w in range(1 << 8):
    raw = (tuple(int(x) for x in col8[:, w]), tuple(int(x) for x in diag8[:, w]))
    raw_key_of[w] = raw
    sig_to_states[rows[w].tobytes()].add(raw)
multi = [sorted(v) for v in sig_to_states.values() if len(v) > 1]
print(f"signature classes containing >1 raw state: {len(multi)}; sizes {[len(v) for v in multi]}")
pairs_info = []
for group in multi:
    for a, b in combinations(group, 2):
        dcol = [i for i in range(len(a[0])) if a[0][i] != b[0][i]]
        ddiag = [j for j in range(len(a[1])) if a[1][j] != b[1][j]]
        info = {"col_diff": [(i, a[0][i], b[0][i]) for i in dcol], "diag_diff": [(j, a[1][j], b[1][j]) for j in ddiag]}
        pairs_info.append(info)
        print(info)
results["p8_pairs"] = pairs_info

if NMAX >= 20:
    print("\n== p=12: reduced-state classes sharing an L_1 signature at the largest horizon ==")
    col12, diag12 = states_kept[12]
    rc12, rd12 = K.reduce_key(col12, diag12, "both")
    for c in (2, 3):
        q12 = NMAX - 12
        rows12 = sig_rows(12, q12, lambda n, c=c: rho[c][n] >= 1)
        sig_to_red = defaultdict(dict)
        for w in range(1 << 12):
            red = (tuple(int(x) for x in rc12[:, w]), tuple(int(x) for x in rd12[:, w]))
            sig_to_red[rows12[w].tobytes()].setdefault(red, w)
        multi12 = [v for v in sig_to_red.values() if len(v) > 1]
        print(f"c={c} q={q12}: signature classes containing >1 reduced state: {len(multi12)}")
        for v in multi12:
            items = list(v.items())
            for (ra, wa), (rb, wb) in combinations(items, 2):
                ua = "".join(str(1 + ((wa >> (11 - k)) & 1)) for k in range(12))
                ub = "".join(str(1 + ((wb >> (11 - k)) & 1)) for k in range(12))
                dcol = [(i, ra[0][i], rb[0][i]) for i in range(13) if ra[0][i] != rb[0][i]]
                ddiag = [(j, ra[1][j], rb[1][j]) for j in range(12) if ra[1][j] != rb[1][j]]
                # smallest horizon at which they separate, if any
                sep = None
                for qq2 in range(1, q12 + 1):
                    r2 = sig_rows(12, qq2, lambda n, c=c: rho[c][n] >= 1)
                    if r2[wa].tobytes() != r2[wb].tobytes():
                        sep = qq2
                        break
                print(f"  words {ua} {ub}: reduced col diff {dcol} diag diff {ddiag}; raw col {list(map(int, col12[:, wa]))} vs {list(map(int, col12[:, wb]))}; raw diag {list(map(int, diag12[:, wa]))} vs {list(map(int, diag12[:, wb]))}; separated at q={sep}")

print("\n== lemma test: raw states equal after identification -> identical states after appending any symbol, p<=9 ==")
lemma_pairs = 0
lemma_fail = 0
merged_classes_by_p = {}
for p in range(1, 10):
    colp, diagp = states_kept[p]
    rc, rd = K.reduce_key(colp, diagp, "both")
    groups = defaultdict(dict)
    for w in range(1 << p):
        red = (rc[:, w].tobytes(), rd[:, w].tobytes())
        raw = (colp[:, w].tobytes(), diagp[:, w].tobytes())
        groups[red].setdefault(raw, w)
    merged = {k: v for k, v in groups.items() if len(v) > 1}
    merged_classes_by_p[p] = [len(v) for v in merged.values()]
    for red, raws in merged.items():
        reps = list(raws.values())
        for a, b in combinations(reps, 2):
            lemma_pairs += 1
            for s in (1, 2):
                ea = Endpoint()
                for k in range(p):
                    ea.append(1 + ((a >> (p - 1 - k)) & 1))
                eb = Endpoint()
                for k in range(p):
                    eb.append(1 + ((b >> (p - 1 - k)) & 1))
                ea.append(s)
                eb.append(s)
                if ea.column != eb.column or ea.diagonal != eb.diagonal:
                    lemma_fail += 1
    print(f"p={p}: merged reduced classes (sizes) = {merged_classes_by_p[p]}  (E-E13 = {E[p] - E13[p]})")
print(f"lemma: {lemma_pairs} pairs tested, {lemma_fail} failures")
results["lemma"] = {"pairs": lemma_pairs, "fail": lemma_fail, "merged_sizes": merged_classes_by_p}

print("\n== growth ratios ==")
for name, D in (("E", E), ("E13", E13)):
    ps = sorted(D)
    ratios = {p: round(D[p] / D[p - 1], 4) for p in ps if p - 1 in D and p >= 5}
    print(name, ratios)
    if 11 in D and 7 in D:
        print(f"  {name}: geometric mean ratio p=8..11 = {(D[11] / D[7]) ** 0.25:.4f}; p=5..11 = {(D[11] / D[4]) ** (1 / 7):.4f}")
    if max(ps) > 11:
        print(f"  {name}: geometric mean ratio p=12..{max(ps)} = {(D[max(ps)] / D[11]) ** (1 / (max(ps) - 11)):.4f}")
results["elapsed"] = time.time() - t0
with open(f"{SCR}/census_{NMAX}.json", "w") as f:
    json.dump(results, f, indent=1, default=str)
print(f"elapsed {time.time() - t0:.1f}s")
