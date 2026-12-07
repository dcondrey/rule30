"""Control replay of the Z-frontier counting statements of route p1-repeats.

The legal Z-frontier map of docs/rule30/RESULTS-other/RESULTS-variable-length-episode-composition.md
scans a word (a_i, b_i), a_0 = 1, from memory (u, v, alpha) = (0, 0, 0):

    v' = v XOR (alpha OR b_i),   u' = u XOR (v' OR a_i),

survives iff the final u and v agree (common value s, the scalar), and appends
(1, 1 XOR s). The two ORs are the g of the rule p XOR g(q, r) read along the
anti-diagonal pair of RESULTS-alt-trace-fiber.md ("PROVED: the survivor automaton"):
o_j = g(A_j, B_(j-1)) and P_j = g(C_j, A_(j-1)), so in scan order q is the
memory bit (alpha, resp. v') and r is the input bit (b_i, resp. a_i). The
"patched Z" of a control rule replaces both ORs by that rule's g and keeps the
survival test and the appended symbol unchanged. The survival test and the
appended symbol were derived (panel/transcript.md, "O_1 = 1, C_1 = C_2 XOR 1,
P_1 = C_1") using absorption A_1 OR 1 = 1, so the patched Z is the protocol's
"replace the update line" control, not a re-derivation of the control's own
zero-cost reconstruction; see ROUTE-p1-repeats.md.

For each rule and each initial length r <= RMAX the census evolves every legal
start (2^(2r-1) words) to its first failed guard or to CAP updates and tests:

  * survival inequality  r + N + 1 <= 2^(D+1) (r + 2)      (ef2daf141008234d)
  * alternating-run bound L <= a + 3 and constant-run bounds L <= a (s = 1),
    L <= a - 1 (s = 0), a = onset length
  * (C): log2 |C_r(alpha)| + D(alpha) <= 2r - 1            (eff8f28ba3d68065)
  * synchronization: one endpoint per class once |alpha| >= r  (da2572c4de6d3350)
  * zero-cost repeat edges and the C_3(0) = C_3(00), C_6(101) plateaus
  * Z merges at r = 3 (r30-ebb-z-intertwining-obstruction)
  * phase-rank descent/reset and the switch refill family 3 2^(4k-1)
  * the k = 2 sparse-high family sweep (r30-repeat-k2-family-sweep-r1000)

Writes repeats_zscan.json.  uv run --no-project python repeats_zscan.py --rmax 10 --cap 200
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

G = {
    30: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
    90: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 1},
    150: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
    210: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 0},
}


def gvec(g):
    """g on uint8 arrays: q and r are 0/1 arrays."""
    t = np.array([g[(0, 0)], g[(0, 1)], g[(1, 0)], g[(1, 1)]], dtype=np.uint8)
    return lambda q, r: t[(q << 1) | r]


def starts(r):
    n = 1 << (2 * r - 1)
    idx = np.arange(n, dtype=np.int64)
    a = np.zeros((n, r), dtype=np.uint8)
    b = np.zeros((n, r), dtype=np.uint8)
    a[:, 0] = 1
    b[:, 0] = idx & 1
    for k in range(1, r):
        a[:, k] = (idx >> (2 * k - 1)) & 1
        b[:, k] = (idx >> (2 * k)) & 1
    return a, b


def step(a, b, gf):
    n, m = a.shape
    u = np.zeros(n, dtype=np.uint8)
    v = np.zeros(n, dtype=np.uint8)
    prev = np.zeros(n, dtype=np.uint8)
    na = np.empty((n, m + 1), dtype=np.uint8)
    nb = np.empty((n, m + 1), dtype=np.uint8)
    for k in range(m):
        v = v ^ gf(prev, b[:, k])
        u = u ^ gf(v, a[:, k])
        na[:, k] = u
        nb[:, k] = v
        prev = a[:, k]
    alive = u == v
    na[:, m] = 1
    nb[:, m] = 1 ^ v
    return na, nb, alive, v


def scan_word(word, g):
    """Scalar scan of a list of symbols 2a+b; returns (output, u, v)."""
    u = v = prev = 0
    out = []
    for s in word:
        a, b = s >> 1, s & 1
        v ^= g[(prev, b)]
        u ^= g[(v, a)]
        out.append(2 * u + v)
        prev = a
    return out, u, v


def evolve(word, g, cap):
    """Successful tape of one word (list of symbols); None if it outlives cap."""
    tape = []
    for _ in range(cap):
        out, u, v = scan_word(word, g)
        if u != v:
            return tape
        tape.append(v)
        out.append(3 - v)
        word = out
    return None


def repeats(t):
    return sum(t[i] == t[i + 1] for i in range(len(t) - 1))


def runs(tape):
    """Maximal alternating runs and maximal constant runs as (onset index, length, first symbol)."""
    alt, con = [], []
    i = 0
    while i < len(tape):
        j = i + 1
        while j < len(tape) and tape[j] != tape[j - 1]:
            j += 1
        alt.append((i, j - i, tape[i]))
        i = j
    i = 0
    while i < len(tape):
        j = i + 1
        while j < len(tape) and tape[j] == tape[j - 1]:
            j += 1
        con.append((i, j - i, tape[i]))
        i = j
    return alt, con


def word_of(code, n):
    return [(code >> j) & 1 for j in range(n)]


def census(rule, r, cap):
    g = G[rule]
    gf = gvec(g)
    a, b = starts(r)
    n0 = a.shape[0]
    origin = np.arange(n0, dtype=np.int64)
    tape = np.zeros(n0, dtype=np.int64)
    classes = {}  # (n, code) -> G
    endpoints_ok = True
    endpoint_fail = None
    n = 0
    lifetimes = np.zeros(n0, dtype=np.int64)
    final_tapes = np.zeros(n0, dtype=np.int64)
    immortal = 0
    while a.shape[0]:
        if n >= cap:
            immortal = int(a.shape[0])
            lifetimes[origin] = cap
            final_tapes[origin] = tape
            break
        na, nb, alive, s = step(a, b, gf)
        dead = origin[~alive]
        lifetimes[dead] = n
        final_tapes[dead] = tape[~alive]
        a, b = na[alive], nb[alive]
        origin = origin[alive]
        tape = tape[alive] | (s[alive].astype(np.int64) << n)
        n += 1
        if a.shape[0]:
            codes, counts = np.unique(tape, return_counts=True)
            for c, gg in zip(codes.tolist(), counts.tolist()):
                classes[(n, c)] = gg
            if n >= r and endpoints_ok:
                key = np.concatenate([tape[:, None], a.astype(np.int64), b.astype(np.int64)], axis=1)
                uniq = np.unique(key, axis=0)
                if uniq.shape[0] != len(codes):
                    endpoints_ok = False
                    bad = np.unique(uniq[:, 0], return_counts=True)
                    c = int(bad[0][bad[1] > 1][0])
                    endpoint_fail = {"n": n, "tape": "".join(map(str, word_of(c, n))),
                                     "endpoints": int(bad[1][bad[1] > 1][0])}
    # per-prefix checks
    surv_viol = 0
    c_viol = 0
    c_margin_min = None
    max_D = 0
    zero_cost_repeats_presync = 0
    zero_cost_repeats_postsync = 0
    repeat_edges = 0
    for (n, c), gg in classes.items():
        w = word_of(c, n)
        D = repeats(w)
        max_D = max(max_D, D)
        if r + n + 1 > (1 << (D + 1)) * (r + 2):
            surv_viol += 1
        margin = (2 * r - 1) - math.log2(gg) - D
        if margin < -1e-9:
            c_viol += 1
        if D >= 1 and (c_margin_min is None or margin < c_margin_min):
            c_margin_min = margin
        if n >= 2 and w[-1] == w[-2]:
            repeat_edges += 1
            prev = classes.get((n - 1, c & ((1 << (n - 1)) - 1)))
            if prev == gg:
                if n - 1 >= r:
                    zero_cost_repeats_postsync += 1
                else:
                    zero_cost_repeats_presync += 1
    # run bounds from complete tapes (every prefix of a complete tape is covered)
    alt_excess = -99
    con_excess = {0: -99, 1: -99}
    seen = set()
    for o in range(n0):
        L = int(lifetimes[o])
        code = int(final_tapes[o])
        if (L, code) in seen:
            continue
        seen.add((L, code))
        t = word_of(code, L)
        alt, con = runs(t)
        for i, ln, s in alt:
            alt_excess = max(alt_excess, ln - (r + i))
        for i, ln, s in con:
            con_excess[s] = max(con_excess[s], ln - (r + i))
    return {
        "rule": rule, "r": r, "starts": int(n0), "immortal_at_cap": immortal,
        "N_max": int(lifetimes.max()), "B_r_max_D": max_D,
        "survival_ineq_violations": surv_viol,
        "alt_run_excess_max": alt_excess, "alt_run_bound_ok": alt_excess <= 3,
        "const_run_excess_max": {"s0": con_excess[0], "s1": con_excess[1]},
        "const_run_bound_ok": con_excess[0] <= -1 and con_excess[1] <= 0,
        "C_violations": c_viol, "C_margin_min_D>=1": c_margin_min,
        "sync_single_endpoint": endpoints_ok, "sync_failure": endpoint_fail,
        "repeat_edges": repeat_edges,
        "zero_cost_repeat_edges_presync": zero_cost_repeats_presync,
        "zero_cost_repeat_edges_postsync": zero_cost_repeats_postsync,
        "accepted_prefixes": len(classes),
        "classes": classes,
    }


def class_sizes(classes, tapes):
    out = {}
    for t in tapes:
        code = sum(int(ch) << j for j, ch in enumerate(t))
        out[t] = classes.get((len(t), code), 0)
    return out


def merges_r3(rule):
    g = G[rule]
    imgs = {}
    for code in range(1 << 5):
        w = [2 | (code & 1), (code >> 1) & 3, (code >> 3) & 3]
        out, u, v = scan_word(w, g)
        if u == v:
            out.append(3 - v)
            imgs.setdefault(tuple(out), []).append("".join(map(str, w)))
    return {"surviving_words": sum(len(v) for v in imgs.values()), "distinct_images": len(imgs),
            "largest_fibre": max((len(v) for v in imgs.values()), default=0)}


def height_exact(a, b, q):
    R = len(a)
    A = lambda d: a[R - 1 - d] if d < R else 0
    B = lambda d: b[R - 1 - d] if d < R else 0
    c = lambda d: q ^ ((d - 1) % 2)
    best = -1
    for h in range(0, R + 3):
        if all(A(d) == c(d) for d in range(1, h + 2)) and all(B(d) == c(d) for d in range(1, h + 1)):
            best = h
        else:
            break
    return best


def phase_rank_checks(rule, rmax, cap):
    g = G[rule]
    stats = {"repeat_steps": 0, "descent_violations": 0, "H_nonneg_violations": 0,
             "switch_01": 0, "switch_01_H_not_1": 0, "switch_10": 0, "switch_10_H_not_2": 0,
             "identity_violations": 0, "words": 0}
    for r in range(1, rmax + 1):
        for code in range(1 << (2 * r - 1)):
            w = [2 | (code & 1)] + [(code >> (2 * k - 1)) & 3 for k in range(1, r)]
            word = w
            prevH = prevq = None
            rho1 = None
            D = E = J = 0
            rhoN = None
            nsucc = 0
            for _ in range(cap):
                out, u, v = scan_word(word, g)
                if u != v:
                    break
                out.append(3 - v)
                q = v
                a = [s >> 1 for s in out]
                b = [s & 1 for s in out]
                H = height_exact(a, b, q)
                if H < 0:
                    stats["H_nonneg_violations"] += 1
                    H = 0
                rho = len(out) - 1 - H
                nsucc += 1
                if nsucc == 1:
                    rho1 = rho
                else:
                    if q == prevq:
                        stats["repeat_steps"] += 1
                        if H < prevH + 2:
                            stats["descent_violations"] += 1
                        D += 1
                        E += H - prevH - 2
                    elif prevq == 0:
                        stats["switch_01"] += 1
                        if H != 1:
                            stats["switch_01_H_not_1"] += 1
                        J += 1 + prevH - H
                    else:
                        stats["switch_10"] += 1
                        if H != 2:
                            stats["switch_10_H_not_2"] += 1
                        J += 1 + prevH - H
                rhoN = rho
                prevH, prevq = H, q
                word = out
            if nsucc >= 1:
                stats["words"] += 1
                if rhoN != rho1 - D - E + J:
                    stats["identity_violations"] += 1
    return stats


def refill_family(rule, kmax):
    g = G[rule]
    rows = []
    for k in range(1, kmax + 1):
        w = [3] + [2] * (4 * k - 1)
        R = len(w)
        out, u, v = scan_word(w, g)
        if u != v:
            rows.append({"k": k, "R": R, "tape": "", "note": "dies at first update"})
            continue
        out.append(3 - v)
        a1 = [s >> 1 for s in out]; b1 = [s & 1 for s in out]
        H1 = height_exact(a1, b1, v); rho1 = len(out) - 1 - H1
        out2, u2, v2 = scan_word(out, g)
        if u2 != v2:
            rows.append({"k": k, "R": R, "tape": str(v), "rho_after_1": rho1, "note": "dies at second update"})
            continue
        out2.append(3 - v2)
        a2 = [s >> 1 for s in out2]; b2 = [s & 1 for s in out2]
        H2 = height_exact(a2, b2, v2); rho2 = len(out2) - 1 - H2
        rows.append({"k": k, "R": R, "tape": f"{v}{v2}", "H1": H1, "rho1": rho1, "H2": H2, "rho2": rho2,
                     "refill_J": (1 + H1 - H2) if v != v2 else None})
    return rows


def k2_sweep(rule, max_r, cap=81):
    g = G[rule]
    best = {"D": -1}
    immortal = 0
    for r in range(3, max_r + 1):
        for hole in range(1, r - 1):
            for case in range(4):
                w = [2] * r
                w[0] |= case & 1
                w[hole] = 0
                w[hole + 1] |= (case >> 1) & 1
                t = evolve(w, g, cap)
                if t is None:
                    immortal += 1
                    continue
                D = repeats(t)
                if D > best["D"]:
                    best = {"D": D, "r": r, "hole": hole, "case": case, "N": len(t), "tape": "".join(map(str, t))}
    return {"max_r": max_r, "best": best, "outlived_cap": immortal}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rmax", type=int, default=10)
    ap.add_argument("--cap", type=int, default=200)
    ap.add_argument("--rules", type=str, default="30,90,150,210")
    ap.add_argument("--k2", type=int, default=120)
    ap.add_argument("--rank-rmax", type=int, default=8)
    args = ap.parse_args()
    rules = [int(x) for x in args.rules.split(",")]
    report = {"date": "2026-09-29", "rmax": args.rmax, "cap": args.cap, "rules": {}}
    t0 = time.time()
    for rule in rules:
        per_r = []
        plateaus = {}
        for r in range(1, args.rmax + 1):
            c = census(rule, r, args.cap)
            cl = c.pop("classes")
            if r == 3:
                plateaus.update(class_sizes(cl, ["0", "00"]))
            if r == 6:
                plateaus.update(class_sizes(cl, ["101", "1011", "10111", "101110", "1011100"]))
            per_r.append(c)
            print(rule, r, {k: c[k] for k in ("N_max", "B_r_max_D", "immortal_at_cap", "survival_ineq_violations",
                                              "alt_run_excess_max", "C_violations", "sync_single_endpoint",
                                              "zero_cost_repeat_edges_presync", "zero_cost_repeat_edges_postsync")},
                  f"{time.time()-t0:.0f}s", flush=True)
        report["rules"][rule] = {
            "census": per_r,
            "plateaus": plateaus,
            "merges_r3": merges_r3(rule),
            "phase_rank": phase_rank_checks(rule, args.rank_rmax, args.cap),
            "refill_family": refill_family(rule, 6),
            "k2_sweep": k2_sweep(rule, args.k2),
        }
        print(rule, "plateaus", plateaus, "merges", report["rules"][rule]["merges_r3"], flush=True)
        print(rule, "phase_rank", report["rules"][rule]["phase_rank"], flush=True)
        print(rule, "refill", report["rules"][rule]["refill_family"], flush=True)
        print(rule, "k2", report["rules"][rule]["k2_sweep"], flush=True)
    (HERE / "repeats_zscan.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
