#!/usr/bin/env python
"""Independent checker for RESULTS-DEMAND-TRANSIENT.md.

Phases (CLI): gate | census NLO NHI | words | extras.
Kernel: psi_kernel.Endpoint (shared oracle) for the pure-Python path; own
vectorised endpoint build, G_c (inverted CONE rows) and dictated-symbol
column inversion for the census.  Nothing imported from demand_transient.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from itertools import product

import numpy as np

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)
from psi_kernel import BOUNDARY, CONE, Endpoint  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

INVCONE = tuple(tuple(CONE[l].index(x) for x in range(4)) for l in range(4))
INVBOUNDARY = tuple(BOUNDARY.index(x) for x in range(4))
CONE_NP = np.array(CONE, dtype=np.int8)
INVCONE_NP = np.array(INVCONE, dtype=np.int8)
BOUNDARY_NP = np.array(BOUNDARY, dtype=np.int8)
INVBOUNDARY_NP = np.array(INVBOUNDARY, dtype=np.int8)

for l in range(4):
    assert sorted(CONE[l]) == [0, 1, 2, 3], CONE
    for x in range(4):
        assert CONE[l][INVCONE[l][x]] == x
assert sorted(BOUNDARY) == [0, 1, 2, 3]


# ---------------------------------------------------------------- pure Python (oracle path)
def gc_step_py(fibre, c):
    n = len(fibre)
    T = [0] * (n + 1)
    T[n] = c
    for j in range(n - 1, -1, -1):
        T[j] = INVCONE[fibre[j]][T[j + 1]]
    return tuple(T[:n])


def endpoint_of(W):
    ep = Endpoint()
    for s in W:
        ep.append(s)
    return ep


def dictated_symbol_peek(ep, n, c):
    hits = [s for s in range(4) if ep.peek(s)[1][n] == c]
    assert len(hits) == 1, (ep.column, n, c, hits)
    return hits[0]


def dictated_symbol_inv(ep, n, c):
    fibre = tuple(ep.diagonal[:n])
    t0 = gc_step_py(fibre, c)[0]
    L = ep.length
    col = ep.column
    v = t0
    for i in range(L):
        v = INVCONE[col[i + 1]][v]
    return INVBOUNDARY[v]


def rho_common(W, c):
    """The common-facts wide-grammar run: peek s in {1,2}, cut == c, no 11, cap n+4."""
    n = len(W)
    ep = endpoint_of(W)
    prev = W[-1]
    rho = 0
    while rho < n + 4:
        hits = [s for s in (1, 2) if ep.peek(s)[1][n] == c]
        assert len(hits) <= 1
        if not hits:
            break
        s = hits[0]
        if prev == 1 and s == 1:
            break
        ep.append(s)
        prev = s
        rho += 1
    return rho


def oracle_walk(W, c, steps=None):
    """Feed the peek-dictated symbol; return (tau, pi, e*, rho_hc_prefix) from the oracle alone."""
    n = len(W)
    ep = endpoint_of(W)
    seen = {}
    fibres = []
    es = []
    k = 0
    F = tuple(ep.diagonal[:n])
    limit = steps if steps is not None else 10 ** 6
    while F not in seen and k < limit:
        seen[F] = k
        fibres.append(F)
        e = dictated_symbol_peek(ep, n, c)
        es.append(e)
        ep.append(e)
        assert ep.diagonal[n] == c
        F = tuple(ep.diagonal[:n])
        k += 1
    if F in seen:
        tau = seen[F]
        pi = k - tau
    else:
        tau = pi = None
    prev = W[-1]
    rho = 0
    for e in es:
        if e not in (1, 2) or (prev == 1 and e == 1) or rho >= n + 4:
            break
        rho += 1
        prev = e
    return tau, pi, es, rho


def phase_gate():
    t0 = time.time()
    pairs = 0
    for n in range(3, 9):
        for W in product((1, 2), repeat=n):
            for c in (2, 3):
                ep = endpoint_of(W)
                F = tuple(ep.diagonal)
                assert len(F) == n
                es = []
                for _ in range(3 * n + 8):
                    e = dictated_symbol_peek(ep, n, c)
                    assert e == dictated_symbol_inv(ep, n, c), (W, c, e)
                    ep.append(e)
                    exp = gc_step_py(F, c)
                    assert tuple(ep.diagonal[:n]) == exp, (W, c, ep.diagonal, exp)
                    assert ep.diagonal[n] == c
                    F = exp
                    es.append(e)
                prev = W[-1]
                rho_hc = 0
                for e in es:
                    if e not in (1, 2) or (prev == 1 and e == 1) or rho_hc >= n + 4:
                        break
                    rho_hc += 1
                    prev = e
                assert rho_hc == rho_common(W, c), (W, c, rho_hc, rho_common(W, c))
                pairs += 1
    res = {"pairs": pairs, "steps": "3n+8", "elapsed_s": round(time.time() - t0, 1)}
    print("gate:", res)
    json.dump(res, open(os.path.join(OUT, "gate.json"), "w"), indent=1)


# ---------------------------------------------------------------- vectorised path
def build_endpoint(syms):
    N, n = syms.shape
    column = np.zeros((N, 1), np.int8)
    diagonal = np.zeros((N, 0), np.int8)
    for u in range(n):
        e = syms[:, u]
        L = u
        newc = np.empty((N, L + 1), np.int8)
        newc[:, L] = BOUNDARY_NP[e]
        for i in range(L - 1, -1, -1):
            newc[:, i] = CONE_NP[column[:, i + 1], newc[:, i + 1]]
        newd = np.empty((N, L + 1), np.int8)
        newd[:, 0] = newc[:, 0]
        for i in range(L):
            newd[:, i + 1] = CONE_NP[diagonal[:, i], newd[:, i]]
        column = np.concatenate([newc, e[:, None]], axis=1)
        diagonal = newd
    return column, diagonal


INVCONE_FLAT = INVCONE_NP.reshape(16)


def gc_step_vec(F, c):
    N, n = F.shape
    T = np.empty((N, n + 1), np.int8)
    T[:, n] = c
    for j in range(n - 1, -1, -1):
        T[:, j] = INVCONE_FLAT[F[:, j].astype(np.int16) * 4 + T[:, j + 1]]
    return T[:, :n]


def gc_step_pack(F, c):
    N, n = F.shape
    T = np.empty((N, n + 1), np.int8)
    T[:, n] = c
    key = np.zeros(N, np.int64)
    for j in range(n - 1, -1, -1):
        col = INVCONE_FLAT[F[:, j].astype(np.int16) * 4 + T[:, j + 1]]
        T[:, j] = col
        key |= col.astype(np.int64) << (2 * j)
    return T[:, :n], key


def pack(F):
    out = np.zeros(F.shape[0], np.int64)
    for j in range(F.shape[1]):
        out |= F[:, j].astype(np.int64) << (2 * j)
    return out


def orbit_vec(F0, c, S, want_states=True):
    """tau, pi per row, verified; plus the distinct packed states visited."""
    N, n = F0.shape
    P = np.empty((N, S + 1), np.int64)
    F = F0
    P[:, 0] = pack(F)
    for k in range(1, S + 1):
        F, P[:, k] = gc_step_pack(F, c)
    Ps = np.sort(P, axis=1)
    neq = Ps[:, 1:] != Ps[:, :-1]
    first = np.ones((N, S + 1), bool)
    first[:, 1:] = neq
    last = np.ones((N, S + 1), bool)
    last[:, :-1] = neq
    distinct = first.sum(1)
    tau = (first & last).sum(1).astype(np.int64)
    pi = (distinct - tau).astype(np.int64)
    ok = (tau + 2 * pi <= S + 1) & (pi >= 1)
    idx = np.arange(N)
    maxpi = int(pi.max()) if N else 0
    cl = lambda a: np.minimum(a, S)  # noqa: E731
    for k in range(maxpi):
        m = (k < pi) & ok
        ok[m] &= P[idx[m], cl(tau[m] + k)] == P[idx[m], cl(tau[m] + pi[m] + k)]
    m = (tau > 0) & ok
    ok[m] &= P[idx[m], tau[m] - 1] != P[idx[m], cl(tau[m] - 1 + pi[m])]
    for d in range(1, maxpi):
        m = (d < pi) & ok
        ok[m] &= P[idx[m], cl(tau[m])] != P[idx[m], cl(tau[m] + d)]
    states = np.unique(P) if want_states else None
    if not ok.all():
        bad = ~ok
        if S > 64 * n + 1024:
            raise RuntimeError(f"orbit did not close within {S} steps for {bad.sum()} rows")
        t2, p2, s2 = orbit_vec(F0[bad], c, 2 * S, want_states)
        tau[bad] = t2
        pi[bad] = p2
        if want_states:
            states = np.union1d(states, s2)
    return tau, pi, states


def rho_vec(column, F0, c, maxrows):
    N, n = F0.shape
    rho = np.zeros(N, np.int32)
    alive = np.arange(N)
    col = column
    F = F0
    for _ in range(maxrows):
        M = alive.size
        if M == 0:
            break
        L = col.shape[1] - 1
        newF = gc_step_vec(F, c)
        newc = np.empty((M, L + 1), np.int8)
        newc[:, 0] = newF[:, 0]
        for i in range(L):
            newc[:, i + 1] = INVCONE_NP[col[:, i + 1], newc[:, i]]
        sym = INVBOUNDARY_NP[newc[:, L]]
        prev = col[:, L]
        surv = ((sym == 1) | (sym == 2)) & ~((prev == 1) & (sym == 1))
        rho[alive[surv]] += 1
        alive = alive[surv]
        col = np.concatenate([newc[surv], sym[surv, None]], axis=1)
        F = newF[surv]
    return rho


def dictated_seq_vec(column, F0, c, S):
    """Full 4-state dictated continuation for S steps (no death), plus fibre packs before each step."""
    N, n = F0.shape
    E = np.empty((N, S), np.int8)
    K = np.empty((N, S), np.int64)
    col = column
    F = F0
    for j in range(S):
        L = col.shape[1] - 1
        K[:, j] = pack(F)
        newF = gc_step_vec(F, c)
        newc = np.empty((N, L + 1), np.int8)
        newc[:, 0] = newF[:, 0]
        for i in range(L):
            newc[:, i + 1] = INVCONE_NP[col[:, i + 1], newc[:, i]]
        sym = INVBOUNDARY_NP[newc[:, L]]
        E[:, j] = sym
        col = np.concatenate([newc, sym[:, None]], axis=1)
        F = newF
    return E, K


def sources_chunk(n, start, count):
    idx = np.arange(start, start + count, dtype=np.int64)
    bits = (idx[:, None] >> (n - 1 - np.arange(n))) & 1
    return (1 + bits).astype(np.int8)


def wstr(row):
    return "".join(str(int(x)) for x in row)


def new_agg():
    return {
        "D": -1, "deep": [], "n_deep": 0,
        "max_tau": -1, "argmax_tau": None, "argmax_index": None,
        "tau_hist": np.zeros(4096, np.int64), "pi_hist": np.zeros(4096, np.int64),
        "rho_hist": np.zeros(256, np.int64), "rmt_hist": np.zeros(8192, np.int64),
        "max_rmt": -10 ** 9, "over_tau": 0, "over_tau_plus_pi": 0,
        "words": 0, "tau_le_n": 0,
        "by_grammar": {g: {"words": 0, "D": -1, "max_tau": -1, "argmax_tau": None} for g in ("hc", "narrow")},
        "states": [],
    }


RMT_OFF = 4096


def update_agg(a, n, start, syms, tau, pi, rho, hc, narrow, states):
    N = syms.shape[0]
    a["words"] += N
    m = int(rho.max())
    if m > a["D"]:
        a["D"] = m
        a["deep"] = []
        a["n_deep"] = 0
    if m == a["D"]:
        w = np.nonzero(rho == m)[0]
        a["n_deep"] += int(w.size)
        for i in w:
            a["deep"].append({"W": wstr(syms[i]), "rho": int(rho[i]), "tau": int(tau[i]), "pi": int(pi[i])})
    mt = int(tau.max())
    if mt > a["max_tau"]:
        a["max_tau"] = mt
        i = int(np.argmax(tau))
        a["argmax_tau"] = wstr(syms[i])
        a["argmax_index"] = start + i
    a["tau_hist"] += np.bincount(tau, minlength=4096)[:4096]
    a["pi_hist"] += np.bincount(pi, minlength=4096)[:4096]
    a["rho_hist"] += np.bincount(rho, minlength=256)[:256]
    rmt = rho.astype(np.int64) - tau + RMT_OFF
    a["rmt_hist"] += np.bincount(rmt, minlength=8192)[:8192]
    a["max_rmt"] = max(a["max_rmt"], int((rho - tau).max()))
    a["over_tau"] += int((rho > tau).sum())
    a["over_tau_plus_pi"] += int((rho > tau + pi).sum())
    a["tau_le_n"] += int((tau <= n).sum())
    for g, mask in (("hc", hc), ("narrow", narrow)):
        G = a["by_grammar"][g]
        G["words"] += int(mask.sum())
        if mask.any():
            G["D"] = max(G["D"], int(rho[mask].max()))
            mtg = int(tau[mask].max())
            if mtg > G["max_tau"]:
                G["max_tau"] = mtg
                cand = np.nonzero(mask & (tau == mtg))[0]
                G["argmax_tau"] = wstr(syms[cand[0]])
    if states is not None:
        a["states"].append(states)


def finish_agg(a):
    out = {k: v for k, v in a.items() if k not in ("tau_hist", "pi_hist", "rho_hist", "rmt_hist", "states")}
    out["tau_hist"] = {int(k): int(v) for k, v in enumerate(a["tau_hist"]) if v}
    out["pi_hist"] = {int(k): int(v) for k, v in enumerate(a["pi_hist"]) if v}
    out["rho_hist"] = {int(k): int(v) for k, v in enumerate(a["rho_hist"]) if v}
    out["rho_minus_tau_hist"] = {int(k) - RMT_OFF: int(v) for k, v in enumerate(a["rmt_hist"]) if v}
    if a["states"]:
        allst = a["states"][0] if len(a["states"]) == 1 else np.unique(np.concatenate(a["states"]))
        out["distinct_fibres_visited"] = int(allst.size)
    return out


def phase_census(nlo, nhi, chunk_bits, states_max_n):
    path = os.path.join(OUT, f"census_{nlo}_{nhi}.json")
    recs = []
    for n in range(nlo, nhi + 1):
        t0 = time.time()
        N = 1 << n
        CH = min(N, 1 << chunk_bits)
        S = 3 * n + 16
        aggs = {2: new_agg(), 3: new_agg()}
        src_fibres = []
        for start in range(0, N, CH):
            syms = sources_chunk(n, start, CH)
            column, diagonal = build_endpoint(syms)
            F0 = diagonal
            hc = ~((syms[:, :-1] == 1) & (syms[:, 1:] == 1)).any(1)
            five = np.zeros(CH, bool)
            for j in range(n - 4):
                five |= (syms[:, j:j + 5] == 2).all(1)
            narrow = hc & ~five
            if n <= states_max_n:
                src_fibres.append(np.unique(pack(F0)))
            _, first, inv = np.unique(pack(F0), return_index=True, return_inverse=True)
            F0u = F0[first]
            for c in (2, 3):
                tau_u, pi_u, states = orbit_vec(F0u, c, S, want_states=(n <= states_max_n))
                tau = tau_u[inv]
                pi = pi_u[inv]
                rho = rho_vec(column, F0, c, n + 4)
                update_agg(aggs[c], n, start, syms, tau, pi, rho, hc, narrow, states)
            print(f"  n={n} chunk {start // CH + 1}/{N // CH} {time.time() - t0:.1f}s", flush=True)
        for c in (2, 3):
            r = finish_agg(aggs[c])
            r["n"] = n
            r["c"] = c
            r["elapsed_s"] = round(time.time() - t0, 1)
            if src_fibres:
                r["distinct_source_fibres"] = int(np.unique(np.concatenate(src_fibres)).size)
            recs.append(r)
            print(f"n={n} c={c} words={r['words']} D={r['D']} n_deep={r['n_deep']} max_tau={r['max_tau']} "
                  f"argmax={r['argmax_tau']} pi={r['pi_hist']} max(rho-tau)={r['max_rmt']} "
                  f">tau:{r['over_tau']} >tau+pi:{r['over_tau_plus_pi']} tau<=n:{r['tau_le_n']} "
                  f"hc={r['by_grammar']['hc']} narrow={r['by_grammar']['narrow']} "
                  f"fibres={r.get('distinct_fibres_visited')} src_fibres={r.get('distinct_source_fibres')} "
                  f"t={r['elapsed_s']}s", flush=True)
        json.dump({"records": recs}, open(path, "w"), indent=1)
    print("wrote", path)


# ---------------------------------------------------------------- recorded words through the oracle
def phase_words():
    rec = json.load(open(os.path.join(P1, "demand_transient.json")))
    out = []
    t0 = time.time()
    for r in rec["records"]:
        n, c = r["n"], r["c"]
        items = [("argmax_tau", r["argmax_tau"], {"tau": r["max_tau"]})]
        for g in ("hc", "narrow"):
            items.append((f"{g}_argmax", r["by_grammar"][g]["argmax_tau"], {"tau": r["by_grammar"][g]["max_tau"]}))
        for d in r["deep"]:
            items.append(("deep", d["W"], {"rho": d["rho"], "tau": d["tau"], "pi": d["pi"]}))
        for kind, Ws, exp in items:
            W = tuple(int(ch) for ch in Ws)
            assert len(W) == n
            tau, pi, es, rho_hc = oracle_walk(W, c)
            rho_c = rho_common(W, c)
            got = {"tau": tau, "pi": pi, "rho": rho_c}
            ok = all(got[k] == v for k, v in exp.items()) and rho_hc == rho_c and pi % 4 == 0
            hcw = "11" not in Ws
            narroww = hcw and "22222" not in Ws
            out.append({"n": n, "c": c, "kind": kind, "W": Ws, "expected": exp, "got": got,
                        "rho_hc_prefix": rho_hc, "hc": hcw, "narrow": narroww, "ok": ok})
    bad = [o for o in out if not o["ok"]]
    print(f"words: {len(out)} checked, {len(bad)} mismatches, {time.time() - t0:.1f}s")
    for b in bad[:20]:
        print("  MISMATCH", b)
    json.dump({"checked": len(out), "mismatches": bad, "items": out}, open(os.path.join(OUT, "words.json"), "w"), indent=1)


# ---------------------------------------------------------------- extras for the readings
def phase_extras():
    res = {}
    # (a) rho_vec vs the common-facts rho (oracle) exhaustively n=3..11
    t0 = time.time()
    mism = 0
    tot = 0
    for n in range(3, 12):
        syms = sources_chunk(n, 0, 1 << n)
        column, diagonal = build_endpoint(syms)
        for c in (2, 3):
            rv = rho_vec(column, diagonal, c, n + 4)
            tau, pi, _ = orbit_vec(diagonal, c, 3 * n + 16, want_states=False)
            for i in range(1 << n):
                W = tuple(int(x) for x in syms[i])
                r = rho_common(W, c)
                tot += 1
                if r != int(rv[i]):
                    mism += 1
                if n <= 9:
                    t, p, _, _ = oracle_walk(W, c)
                    if (t, p) != (int(tau[i]), int(pi[i])):
                        mism += 1
    res["rho_vec_vs_oracle"] = {"pairs": tot, "mismatches": mism, "n": "3..11 (tau,pi oracle n<=9)", "elapsed_s": round(time.time() - t0, 1)}
    print(res["rho_vec_vs_oracle"], flush=True)

    # (b) is e*_u a function of the fibre F_{u-1} alone?  and is e* periodic with period pi from tau?
    t0 = time.time()
    fdep = {}
    for n in range(3, 13):
        syms = sources_chunk(n, 0, 1 << n)
        column, diagonal = build_endpoint(syms)
        S = 3 * n + 16
        for c in (2, 3):
            E, K = dictated_seq_vec(column, diagonal, c, S)
            tau, pi, _ = orbit_vec(diagonal, c, S, want_states=False)
            keys = (K.ravel() << 2) | E.ravel().astype(np.int64)
            uk = np.unique(keys)
            nf = np.unique(uk >> 2).size
            # periodicity of e* from tau with period pi
            N = 1 << n
            per_ok = np.ones(N, bool)
            first_bad = np.full(N, -1)
            for i in range(N):
                t, p = int(tau[i]), int(pi[i])
                for j in range(t, S - p):
                    if E[i, j] != E[i, j + p]:
                        per_ok[i] = False
                        first_bad[i] = j
                        break
            # eventual periodicity of e* with period pi: earliest j0 such that E[j] == E[j+p] for all j >= j0
            lag = np.zeros(N, np.int64)
            for i in range(N):
                p = int(pi[i])
                j0 = S - p
                while j0 > 0 and E[i, j0 - 1] == E[i, j0 - 1 + p]:
                    j0 -= 1
                lag[i] = j0 - int(tau[i])
            fdep[f"{n},{c}"] = {"pairs": int(keys.size), "distinct_keys": int(uk.size), "distinct_fibres": int(nf),
                                "fibre_determines_e": bool(uk.size == nf),
                                "e_periodic_from_tau_count": int(per_ok.sum()), "N": N,
                                "max_extra_lag": int(lag.max()), "lag_hist": {int(k): int(v) for k, v in zip(*np.unique(lag, return_counts=True))}}
            print(n, c, fdep[f"{n},{c}"], flush=True)
    res["e_star_dependence"] = fdep
    res["e_star_elapsed_s"] = round(time.time() - t0, 1)

    # (c) random (generically unreachable) fibres: does pi vary off the reachable set?
    t0 = time.time()
    rng = np.random.default_rng(1)
    rnd = {}
    for n in range(10, 23):
        F = rng.integers(0, 4, size=(1 << 15, n), dtype=np.int8)
        for c in (2, 3):
            tau, pi, _ = orbit_vec(F, c, 3 * n + 16, want_states=False)
            rnd[f"{n},{c}"] = {"sample": 1 << 15, "seed": 1, "pi_values": {int(k): int(v) for k, v in zip(*np.unique(pi, return_counts=True))},
                               "max_tau": int(tau.max()), "median_tau": float(np.median(tau))}
            print("random", n, c, rnd[f"{n},{c}"], flush=True)
    res["random_fibres"] = rnd
    res["random_elapsed_s"] = round(time.time() - t0, 1)

    # (d) family extrapolation n = 23..40: all-ones prefix + tail (|tail| <= 7) and alternating prefix + tail
    t0 = time.time()
    fam = {}
    for n in range(23, 41):
        words = []
        labels = []
        for t in range(1, 8):
            for tail in product((1, 2), repeat=t):
                words.append((1,) * (n - t) + tail)
                labels.append("ones")
                for startsym in (1, 2):
                    pre = tuple(startsym if (k % 2 == 0) else 3 - startsym for k in range(n - t))
                    words.append(pre + tail)
                    labels.append("alt")
        syms = np.array(words, dtype=np.int8)
        labels = np.array(labels)
        column, diagonal = build_endpoint(syms)
        for c in (2, 3):
            tau, pi, _ = orbit_vec(diagonal, c, 4 * n + 32, want_states=False)
            rho = rho_vec(column, diagonal, c, n + 4)
            entry = {}
            for lab in ("ones", "alt"):
                m = labels == lab
                i = int(np.argmax(np.where(m, tau, -1)))
                entry[lab] = {"max_tau": int(tau[m].max()), "argmax": wstr(syms[i]), "pi_values": sorted(set(int(x) for x in pi[m]))}
            entry["max_tau_both"] = int(tau.max())
            entry["max_tau_minus_2n"] = int(tau.max()) - 2 * n
            entry["max_rho_minus_tau"] = int((rho - tau).max())
            fam[f"{n},{c}"] = entry
            print("family", n, c, entry, flush=True)
    res["families"] = fam
    res["families_elapsed_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "extras.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("gate")
    p = sub.add_parser("census")
    p.add_argument("nlo", type=int)
    p.add_argument("nhi", type=int)
    p.add_argument("--chunk-bits", type=int, default=19)
    p.add_argument("--states-max-n", type=int, default=20)
    sub.add_parser("words")
    sub.add_parser("extras")
    a = ap.parse_args()
    if a.cmd == "gate":
        phase_gate()
    elif a.cmd == "census":
        phase_census(a.nlo, a.nhi, a.chunk_bits, a.states_max_n)
    elif a.cmd == "words":
        phase_words()
    elif a.cmd == "extras":
        phase_extras()


if __name__ == "__main__":
    main()
