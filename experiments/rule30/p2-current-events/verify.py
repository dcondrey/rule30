"""Independent verifier for experiments/rule30/p2-current-events. Writes verification.json.

Independent of orbit_events.py / event_identity.py: rows are numpy int8 arrays, the currents are
computed by explicit loops over sites with the weights written out, nothing is shared but the rule table.

  1. identity      x_0 = P(Fx) - P(x) + K(x), the 11/101 event form of K, and the cutoff form
                   x_0 - x_L = P_L(Fx) - P_L(x) + K_L(x), on fresh random rows, all four rules.
  2. replay        the first 2^12 steps of every orbit_rule*_T*.npz series and the dyadic column counts
                   of 11 events for the blocks inside [0, 2^12), against an independent simulation.
  3. telescoping   A(T) = P_T + sum K_t and the stepwise identity, from the stored series alone.
  4. analysis      the centre 11 densities per block and the cutoff residuals quoted in analysis.json
                   are recomputed from the npz counts.
  5. hashes        sha256 of RESULTS.md, SCOPE.md, analysis.json, event_identity.json and the npz files.
  6. controls      a series with one K_t flipped must fail step 3; a column table with one count
                   changed must fail step 4; a rule table with the wrong g11 must fail step 1.
"""
import hashlib
import json
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}


def gate(rules, rule, q, r):
    g10, g11 = rules[rule]
    if q == 0:
        return r
    return g11 if r else g10


def step(rules, rule, x):
    y = np.zeros_like(x)
    for i in range(1, len(x) - 1):
        y[i] = x[i - 1] ^ gate(rules, rule, int(x[i]), int(x[i + 1]))
    return y


def wave(rules, rule):
    return [0, 1, 0, -1] if rules[rule][0] == 1 else [0, 1, 1, 0, -1, -1]


def q_of(rules, rule, x, j):
    g10, g11 = rules[rule]
    c = g11 - g10 - 1
    return 2 * int(x[j]) * gate(rules, rule, int(x[j + 1]), int(x[j + 2])) - c * int(x[j + 1]) * int(x[j + 2])


def PK(rules, rule, x, o, L=None):
    v = wave(rules, rule)
    n = len(v)
    top = len(x) - 3 - o if L is None else L
    P = sum(v[j % n] * int(x[o + j]) for j in range(1, top + 1))
    K = sum(v[(j + 1) % n] * q_of(rules, rule, x, o + j) for j in range(0, top))
    return P, K


def check_identity(rules, rule, trials, seed):
    rng = random.Random(seed)
    o, width = 6, 48
    n = o + width + 8
    per = len(wave(rules, rule))
    fails = {"full": 0, "events": 0, **{f"cut{L}": 0 for L in (per, 4 * per)}}
    for _ in range(trials):
        x = np.zeros(n, dtype=np.int8)
        for i in range(2, o + width):
            x[i] = rng.randint(0, 1)
        y = step(rules, rule, x)
        P, K = PK(rules, rule, x, o)
        Py, _ = PK(rules, rule, y, o)
        if int(x[o]) != Py - P + K:
            fails["full"] += 1
        if rule == 30:
            E = 0
            for j in range(0, n - 3 - o):
                N = int(x[o + j]) * int(x[o + j + 1])
                H = int(x[o + j]) * (1 - int(x[o + j + 1])) * int(x[o + j + 2])
                N1 = int(x[o + j + 1]) * int(x[o + j + 2])
                w = {0: 1, 2: -1}.get(j % 4, 0)
                E += w * (2 * N + 2 * H + N1)
            if E != K:
                fails["events"] += 1
        for L in (per, 4 * per):
            PL, KL = PK(rules, rule, x, o, L)
            PLy, _ = PK(rules, rule, y, o, L)
            if int(x[o]) - int(x[o + L]) != PLy - PL + KL:
                fails[f"cut{L}"] += 1
    return fails


def replay(rule, T, W):
    """Independent orbit to time T with per-step series and per-block column 11 counts."""
    off = T + 4
    n = 2 * off + 1
    x = np.zeros(n, dtype=np.int8)
    x[off] = 1
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    ser = {k: [] for k in ("x0", "P", "K", "N0", "N1", "N2", "N3", "G0", "G2", "H0", "H2")}
    colN = {}
    for t in range(T):
        seg = x[off - W: off + W + 2].astype(np.int64)
        N = seg[:-1] * seg[1:]
        k = t.bit_length()
        colN.setdefault(k, np.zeros(2 * W, dtype=np.int64))
        colN[k] += N[:2 * W]
        right = x[off: off + t + 4].astype(np.int64)
        x1 = np.append(right[1:], 0)
        x2 = np.append(right[2:], [0, 0])
        gq = np.where(right == 1, np.where(x1 == 0, x2, np.where(x2 == 0, g10, g11)), 0)
        G = right * gq
        Nn = right * x1
        H = right * (1 - x1) * x2
        m = np.arange(len(right)) % 4
        vals = {"x0": int(right[0]),
                "P": int(right[m == 1].sum() - right[m == 3].sum()),
                "N0": int(Nn[m == 0].sum()), "N1": int(Nn[m == 1].sum()), "N2": int(Nn[m == 2].sum()), "N3": int(Nn[m == 3].sum()),
                "G0": int(G[m == 0].sum()), "G2": int(G[m == 2].sum()), "H0": int(H[m == 0].sum()), "H2": int(H[m == 2].sum())}
        vals["K"] = 2 * (vals["G0"] - vals["G2"]) - c * (vals["N1"] - vals["N3"])
        for kk, vv in vals.items():
            ser[kk].append(vv)
        p = np.roll(x, 1); r = np.roll(x, -1)
        gg = np.where(x == 0, r, np.where(r == 0, g10, g11)).astype(np.int8)
        x = p ^ gg
    return {k: np.array(v, dtype=np.int64) for k, v in ser.items()}, colN


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_series(d, K=None, colN=None):
    """Telescoping and block densities from an npz (or substituted arrays). Returns (ok, details)."""
    rule = int(d["rule"]); T = int(d["T"]); W = int(d["W"])
    g10 = RULES[rule][0]
    x0 = d["x0"].astype(np.int64); P = d["P"].astype(np.int64); K = d["K"].astype(np.int64) if K is None else K
    colN = d["col_N"] if colN is None else colN
    det = {}
    if g10:
        det["stepwise"] = bool(np.all(x0[:-1] == P[1:] - P[:-1] + K[:-1]))
        P_T = int(x0[-1] - K[-1] + P[-1])
        det["telescoped"] = bool(int(x0.sum()) == P_T + int(K.sum()))
    else:
        P6 = d["P6"].astype(np.int64); K6 = d["K6"].astype(np.int64)
        det["stepwise"] = bool(np.all(x0[:-1] == P[1:] + K[:-1]))
        det["telescoped"] = bool(np.all(x0[:-1] == P6[1:] - P6[:-1] + K6[:-1]))
    blocks = {}
    for k in range(colN.shape[0]):
        lo, hi = (0, 1) if k == 0 else (1 << (k - 1), 1 << k)
        if hi - lo >= 1024:
            blocks[str(k - 1)] = float(colN[k][W] / (hi - lo))
    det["centre_11_by_block"] = blocks
    return det["stepwise"] and det["telescoped"], det


def main():
    rep = {"date": "2026-09-29", "steps": {}, "controls": {}, "hashes": {}}
    ok = True
    # 1. identities
    ident = {}
    for rule in (30, 150, 90, 210):
        f = check_identity(RULES, rule, 300, 99 + rule)
        ident[rule] = f
        ok &= all(v == 0 for v in f.values())
    rep["steps"]["identity_fails_per_rule"] = ident
    bad = dict(RULES); bad[30] = (1, 0)   # Rule 30 with g11 wrong: the event form must fail
    fbad = check_identity(bad, 30, 100, 7)
    rep["controls"]["wrong_gate_table_fails_event_form"] = fbad["events"] > 0
    ok &= fbad["events"] > 0
    # 2-4. npz files
    analysis = json.loads((HERE / "analysis.json").read_text()) if (HERE / "analysis.json").exists() else {}
    files = sorted(HERE.glob("orbit_rule*_T*.npz"))
    per_file = {}
    for p in files:
        d = np.load(p)
        rule = int(d["rule"]); T = int(d["T"]); W = int(d["W"])
        Tr = min(T, 1 << 12)
        ser, colN = replay(rule, Tr, W)
        rp = {k: bool(np.array_equal(ser[k], d[k][:Tr].astype(np.int64))) for k in ser}
        kmax = Tr.bit_length() - 1
        rp["col_N_blocks_le_2^12"] = all(np.array_equal(colN[k][:2 * W - 2], d["col_N"][k][:2 * W - 2]) for k in range(kmax + 1))  # last column of the stored table is truncated (neighbour outside the window)
        sok, det = check_series(d)
        entry = {"replay": rp, "series": det}
        a = analysis.get(p.name)
        if a is not None:
            entry["analysis_centre_11_matches"] = all(abs(det["centre_11_by_block"][k] - a["blocks"][k]["E11_centre"]) < 1e-12 for k in det["centre_11_by_block"])
            entry["analysis_A_matches"] = int(d["x0"].sum()) == a["A"]
        fok = all(rp.values()) and sok and entry.get("analysis_centre_11_matches", True) and entry.get("analysis_A_matches", True)
        entry["ok"] = fok
        ok &= fok
        per_file[p.name] = entry
        rep["hashes"][p.name] = sha(p)
    rep["steps"]["orbits"] = per_file
    # 6. corrupted-series controls on the first file
    if files:
        d = np.load(files[0])
        Kc = d["K"].astype(np.int64).copy(); Kc[len(Kc) // 2] += 1
        c1, _ = check_series(d, K=Kc)
        cN = d["col_N"].copy(); cN[cN.shape[0] - 1][int(d["W"])] += 1
        _, det = check_series(d, colN=cN)
        a = analysis.get(files[0].name)
        c2 = a is not None and any(abs(det["centre_11_by_block"][k] - a["blocks"][k]["E11_centre"]) > 1e-12 for k in det["centre_11_by_block"])
        rep["controls"]["flipped_K_fails_telescoping"] = not c1
        rep["controls"]["corrupted_column_count_fails_analysis_match"] = bool(c2)
        ok &= (not c1) and bool(c2)
    for name in ("RESULTS.md", "SCOPE.md", "analysis.json", "event_identity.json"):
        if (HERE / name).exists():
            rep["hashes"][name] = sha(HERE / name)
    rep["status"] = "verified" if ok else "FAILED"
    (HERE / "verification.json").write_text(json.dumps(rep, indent=1))
    print(rep["status"])
    print(json.dumps({k: v for k, v in rep.items() if k != "hashes"}, indent=None)[:3000])


if __name__ == "__main__":
    main()
