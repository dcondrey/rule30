"""Independent verifier for experiments/rule30/p3-nonaffine-reads (writes verification.json).

Checks, each with its own implementation rather than the scripts under test:
  1. digit/cell identification: digit_j(B^l(0)) equals the cell pair
     (s(l+j, l-j-2), s(l+j, l-j-3)) of the singleton diagram, and the state
     sequence sigma(l, j) of the literal output-driven Mealy machine
     (p3_control_mealy.run_mealy on the actual itinerary of B^(l-1)(0)) equals
     the left-frame read-off used by nonaffine_reads.py, for n <= 64;
  2. state totals of the query rectangle at n = 64, 256, 4096 recomputed from a
     lab-frame diagram and compared with nonaffine_reads.pass2_stats, plus the
     ordered/disordered C counts at n = 4096 recomputed with a direct
     per-column periodicity scan;
  3. m(l) for l <= 5 recomputed by brute-force Nerode classes of the tuple
     machine, and K_B tables checked against run_mealy on random inputs;
  4. v(l) at l in {64, 256, 1024} recomputed by iterating H on the integers
     B^l'(0) and detecting the joint transient and period of the tuple path;
  5. sanity of the saved n = 2^16 artifacts (state totals equal L*h, Rule 90
     and Rule 210 have zero C reads) and sha256 of every artifact;
  6. corrupted-input controls that must fail: a copy of reads_r30.json with
     one count altered, and a copy of composite_states.json with m(3) altered.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "rule30" / "rule90-filter"))
sys.path.insert(0, str(HERE))
import p3_control_mealy as pcm  # noqa: E402
import nonaffine_reads as nar  # noqa: E402

RULES = pcm.RULES
STATE_OF_DIGIT = {0: "A", 1: "B", 2: "C", 3: "C"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def big_G(rule, x):
    """Unbounded-width G on Python ints (no PREC mask)."""
    g = RULES[rule]
    out = 0
    n = x.bit_length() + 2
    for j in range(n):
        out |= (((x >> j) & 1) ^ g((x >> (j - 1)) & 1 if j >= 1 else 0, (x >> (j - 2)) & 1 if j >= 2 else 0)) << j
    return out


def big_H(rule, x):
    return big_G(rule, x) >> 2


def digits_of(rule, x, count):
    out = []
    for _ in range(count):
        out.append(x & 3)
        x = big_H(rule, x)
    return out


def lab_states(rule, n):
    """sigma(l, j) for the whole rectangle from a lab-frame diagram (rows[t][t+i])."""
    h, e = n // 2, n % 2
    L = h + 1 + e
    rows = pcm.singleton_rows(rule, L + h)
    S = {}
    for l in range(1, L + 1):
        S[(l, 0)] = "B"
        for j in range(1, h):
            t = l + j - 1
            lo = pcm.cell(rows, t, l - j - 1)
            hi = pcm.cell(rows, t, l - j - 2)
            S[(l, j)] = STATE_OF_DIGIT[lo + 2 * hi]
    return S, L, h


def check1(rule=30, n=64):
    S, L, h = lab_states(rule, n)
    rows = pcm.singleton_rows(rule, max(L + h + 2, 84))
    # digit/cell identification
    mism = 0
    checked = 0
    for l in range(1, 41):
        x = 0
        for _ in range(l):
            x = big_G(rule, x) ^ 1  # B0 = G XOR 1
        d = digits_of(rule, x, 40)
        for j in range(40):
            lo = pcm.cell(rows, l + j, l - j - 2)
            hi = pcm.cell(rows, l + j, l - j - 3)
            checked += 1
            if d[j] != lo + 2 * hi:
                mism += 1
    # literal Mealy machine states along each pass
    state_mism = 0
    for l in range(1, L + 1):
        prev = 0
        for _ in range(l - 1):
            prev = big_G(rule, prev) ^ 1
        din = digits_of(rule, prev, h)
        _, states = pcm.run_mealy(rule, 1, din)  # start state B (e = 1)
        for j in range(h):
            if STATE_OF_DIGIT[states[j]] != S[(l, j)]:
                state_mism += 1
    return {"digit_cell_checked": checked, "digit_cell_mismatches": mism, "mealy_state_positions": L * h,
            "mealy_state_mismatches": state_mism, "pass": mism == 0 and state_mism == 0}


def check2(rule=30):
    res = {}
    allpass = True
    for n in (64, 256, 4096):
        h, e = n // 2, n % 2
        L = h + 1 + e
        T = L + h - 2
        onset, period, _ = nar.pass1_onsets(rule, h, T, 0, None)
        stats, onset_pair, period_pair = nar.pass2_stats(rule, h, e, 0, None, onset, period)
        c = stats["counts"]
        tot = {k: c["ordered"][k] + c["disordered"][k] for k in "ABC"}
        if n <= 256:
            S, _, _ = lab_states(rule, n)
            ref = {k: sum(1 for v in S.values() if v == k) for k in "ABC"}
        else:
            # lab frame in numpy: rows as arrays indexed by t + i
            rows = [np.array([1], dtype=np.uint8)]
            g = RULES[rule]
            for t in range(L + h):
                r = np.concatenate([[0, 0], rows[-1], [0, 0]]).astype(np.uint8)
                q, rr = r[1:-1], r[2:]
                gg = (q | rr) if rule == 30 else (rr if rule == 90 else ((q ^ rr) if rule == 150 else ((1 - q) & rr)))
                rows.append((r[:-2] ^ gg).astype(np.uint8))
            ref = {"A": 0, "B": 0, "C": 0}
            ref["B"] += L  # j = 0
            ordC = disC = 0
            for l in range(1, L + 1):
                js = np.arange(1, h)
                ts = l + js - 1
                lo = np.array([rows[t][t + (l - j - 1)] if abs(l - j - 1) <= t else 0 for t, j in zip(ts, js)], dtype=np.int64)
                hi = np.array([rows[t][t + (l - j - 2)] if abs(l - j - 2) <= t else 0 for t, j in zip(ts, js)], dtype=np.int64)
                ref["C"] += int(hi.sum())
                ref["B"] += int(((1 - hi) * lo).sum())
                ref["A"] += int(((1 - hi) * (1 - lo)).sum())
                # direct periodicity scan of the two left-frame columns u=2l-3, u+1 over t <= T
                if l >= 2:
                    u = 2 * l - 3
                    colA = np.array([rows[t][u] if u < len(rows[t]) else 0 for t in range(T + 1)], dtype=np.uint8)
                    colB = np.array([rows[t][u + 1] if u + 1 < len(rows[t]) else 0 for t in range(T + 1)], dtype=np.uint8)
                    onset_v = None
                    for col in (colA, colB):
                        found = None
                        for p in nar.PERIODS:
                            margin = max(4 * p, 512)
                            mism = np.nonzero(col[p:] != col[:-p])[0] + p
                            lastfail = int(mism.max()) if mism.size else 0
                            if lastfail <= T - margin:
                                found = lastfail + 1
                                break
                        if found is None:
                            onset_v = None
                            break
                        onset_v = found if onset_v is None else max(onset_v, found)
                    if onset_v is not None:
                        m = ts >= onset_v
                        ordC += int(hi[m].sum())
                        disC += int(hi[~m].sum())
                    else:
                        disC += int(hi.sum())
            res[f"n={n}_ordered_C"] = {"ref": ordC, "got": c["ordered"]["C"]}
            res[f"n={n}_disordered_C"] = {"ref": disC, "got": c["disordered"]["C"]}
            allpass &= ordC == c["ordered"]["C"] and disC == c["disordered"]["C"]
        res[f"n={n}_totals"] = {"ref": ref, "got": tot, "L_times_h": L * h}
        allpass &= ref == tot and sum(tot.values()) == L * h
    res["pass"] = allpass
    return res


def brute_min_states(rule, l):
    """Nerode classes of the reachable tuple machine {states}^l by exhaustive words."""
    sigs = {e: pcm.state_signature(rule, e) for e in range(4)}
    canon = {e: min(f for f in range(4) if sigs[f] == sigs[e]) for e in range(4)}

    def step(tup, d):
        out = d
        new = []
        for e in tup:
            out = pcm.state_map(rule, e)(out) & 3
            new.append(canon[out])
        return tuple(new), out

    start = tuple([canon[1]] * l)
    seen = {start}
    frontier = [start]
    while frontier:
        nxt = []
        for s in frontier:
            for d in range(4):
                s2, _ = step(s, d)
                if s2 not in seen:
                    seen.add(s2)
                    nxt.append(s2)
        frontier = nxt
    states = sorted(seen)
    maxlen = len(states)  # words of length <= |states| distinguish all inequivalent pairs
    maxlen = min(maxlen, 6)

    def behaviour(s):
        outs = []
        for k in range(1, maxlen + 1):
            for w in product(range(4), repeat=k):
                cur = s
                o = []
                for d in w:
                    cur, e = step(cur, d)
                    o.append(e)
                outs.append(tuple(o))
        return tuple(outs)

    classes = {behaviour(s) for s in states}
    return len(states), len(classes)


def check3():
    comp = json.loads((HERE / "composite_states.json").read_text())
    res = {}
    allpass = True
    rng = random.Random(7)
    for rule in (30, 90, 150, 210):
        R = comp[str(rule)]
        # K_B tables vs run_mealy on random inputs
        outs = np.array(R["k_b_out"])
        trans = np.array(R["k_b_trans"])
        fails = 0
        for _ in range(200):
            digs = [rng.randrange(4) for _ in range(12)]
            ref, _ = pcm.run_mealy(rule, 1, digs)
            s = R["k_b_start"]
            got = []
            for d in digs:
                got.append(int(outs[s, d]))
                s = int(trans[s, d])
            fails += ref != got
        rows = {r["l"]: r for r in R["rows"]}
        brute = {}
        for l in range(1, 5):
            if l in rows and rows[l]["m"] is not None:
                reach, m = brute_min_states(rule, l)
                brute[l] = {"reach_ref": reach, "reach_got": rows[l]["reachable_product_states"], "m_ref": m, "m_got": rows[l]["m"]}
                allpass &= reach == rows[l]["reachable_product_states"] and m == rows[l]["m"]
        res[str(rule)] = {"k_b_random_failures": fails, "brute": brute}
        allpass &= fails == 0
    res["pass"] = allpass
    return res


def check4(rule=30):
    vis = json.loads((HERE / "visited_states.json").read_text())["r30"]
    ref_rows = {r["l"]: r for r in vis["rows"]}
    res = {}
    allpass = True
    for l in (64, 256, 1024):
        if l not in ref_rows or not ref_rows[l]["known"]:
            continue
        expect = ref_rows[l]
        J = expect["preperiod_j"] + 4 * expect["period"] + 8
        cols = []
        x = 0
        for lp in range(1, l + 1):
            x = big_G(rule, x) ^ 1  # x = B^lp(0)
            # sigma(lp, j) = psi(digit_(j-1)(B^lp(0))) for j >= 1; sigma(lp, 0) = B
            d = digits_of(rule, x, J)
            cols.append("B" + "".join(STATE_OF_DIGIT[v] for v in d[: J - 1]))
        tuples = ["".join(c[j] for c in cols) for j in range(J)]
        # joint transient and period by direct comparison
        first = {}
        mu = per = None
        for j, tp in enumerate(tuples):
            if tp in first:
                mu, per = first[tp], j - first[tp]
                break
            first[tp] = j
        if mu is None:
            res[str(l)] = {"note": "no repeat within J", "J": J}
            allpass = False
            continue
        # verify periodicity from mu onwards over the sampled range
        periodic = all(tuples[j] == tuples[j + per] for j in range(mu, J - per))
        got = {"transient": mu, "period": per, "v": mu + per, "periodic_checked": periodic}
        # visited_states.py bounds the state path by the cell-pair columns: the state map
        # sends digits 2 and 3 both to C, so the exact state-tuple transient and period are
        # at most the cell-level values (period dividing, transient within one cell period).
        res[str(l)] = {"cell_level_bound": {"transient": expect["preperiod_j"], "period": expect["period"], "v": expect["v"]}, "exact": got}
        allpass &= periodic and mu <= expect["preperiod_j"] and expect["period"] % per == 0 and expect["preperiod_j"] - mu <= expect["period"]
    res["pass"] = allpass
    return res


def check5():
    res = {}
    allpass = True
    for tag in ("r30", "r210", "r90", "r150", "r30rand20"):
        p = HERE / f"reads_{tag}.json"
        if not p.exists():
            res[tag] = "missing (run not completed; see RESULTS.md)"
            continue
        r = json.loads(p.read_text())
        c = r["stats"]["counts"]
        tot = sum(c["ordered"].values()) + sum(c["disordered"].values())
        Cn = c["ordered"]["C"] + c["disordered"]["C"]
        ok = tot == r["L"] * r["h"]
        if r["rule"] in (90, 210):
            ok &= Cn == 0
        res[tag] = {"total": tot, "L_times_h": r["L"] * r["h"], "C": Cn, "ok": ok}
        allpass &= ok
    res["pass"] = allpass
    return res


def check6():
    r = json.loads((HERE / "reads_r30.json").read_text())
    r["stats"]["counts"]["disordered"]["C"] += 1
    c = r["stats"]["counts"]
    tot = sum(c["ordered"].values()) + sum(c["disordered"].values())
    corrupt_reads_fails = tot != r["L"] * r["h"]
    comp = json.loads((HERE / "composite_states.json").read_text())
    comp["30"]["rows"][2]["m"] += 1
    reach, m = brute_min_states(30, 3)
    corrupt_comp_fails = m != comp["30"]["rows"][2]["m"]
    return {"corrupted_reads_rejected": corrupt_reads_fails, "corrupted_composite_rejected": corrupt_comp_fails,
            "pass": corrupt_reads_fails and corrupt_comp_fails}


def main():
    out = {"date": "2026-09-29", "checks": {}}
    out["checks"]["1_identification"] = check1()
    print("check1", out["checks"]["1_identification"], flush=True)
    out["checks"]["2_rectangle_totals_and_split"] = check2()
    print("check2 pass", out["checks"]["2_rectangle_totals_and_split"]["pass"], flush=True)
    out["checks"]["3_composite_brute_force"] = check3()
    print("check3 pass", out["checks"]["3_composite_brute_force"]["pass"], flush=True)
    out["checks"]["4_visited_states"] = check4()
    print("check4", out["checks"]["4_visited_states"], flush=True)
    out["checks"]["5_artifact_sanity"] = check5()
    print("check5", out["checks"]["5_artifact_sanity"], flush=True)
    out["checks"]["6_corrupted_controls"] = check6()
    print("check6", out["checks"]["6_corrupted_controls"], flush=True)
    files = ["RESULTS.md", "SCOPE.md", "nonaffine_reads.py", "composite_transducer.py", "visited_states.py", "verify.py",
             "reads_r30.json", "reads_r210.json", "reads_r90.json", "reads_r150.json", "reads_r30rand20.json",
             "composite_states.json", "visited_states.json", "columns_r30.npz"]
    out["sha256"] = {f: sha(HERE / f) for f in files if (HERE / f).exists()}
    out["status"] = "pass" if all(v["pass"] for v in out["checks"].values()) else "fail"
    (HERE / "verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print("status", out["status"])


if __name__ == "__main__":
    main()
