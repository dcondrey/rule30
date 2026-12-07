#!/usr/bin/env python3
"""Killing-row / survival-row aligned extremal-state comparison (preregistered).

Implements krow_PREREG.md.  Reads estate_census.json (produced by
estate_family_census.py); recomputes every row state by re-forcing from the
stored row-0 live state, so the only thing inherited from the census is the
state list itself, and control 3 re-derives the stored continuations.

The prior analysis (estate_family_analysis.py) compared states at row 0 only.
This one varies the ROW anchor: the killing row and rows counted back from it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

P1 = "experiments/rule30/p1-period2-invariant"
sys.path.insert(0, P1)

from dyadic_periodicity_analyzer import BOUNDARY as _BND, cone_local  # noqa: E402

BOUNDARY = tuple(_BND)
PHI = tuple(tuple(cone_local(l, r) for r in range(4)) for l in range(4))

CENSUS = Path(__file__).with_name("estate_census.json")
NE_CENSUS = Path(__file__).with_name("krow_ne_census.json")
HC_EXTEND = Path(__file__).with_name("krow_hc_extend.json")
NE_MIN = 30   # a p95 below this population size is not reported as a null
# 10..20 both arms; 21..30 hard-core arm only.  `--legacy-ns` restricts to
# 10..20, the range estate_family_analysis.py used, so prereg control 1 can be
# checked against its published fractions on the same denominators.
NS = list(range(10, 31))
if "--legacy-ns" in sys.argv:
    NS = list(range(10, 21))
ARMS = ("all", "hardcore")
CS = (2, 3)
ANCHORS = ("K0", "K1", "K2", "R0")
ALIGNMENTS = ("prefix", "suffix")
STRIDES = (1, 2, 4)


# --- forcing from a LIVE state ---------------------------------------------
def append_live(live, prev, v):
    """Next full edge from live state `live` (= edge[:-1]) and appended symbol.

    append_dependency_edge reads only edge[0..len(edge)-2] == live, never the
    cut cell, so the full edge is recoverable from the live state alone.
    Returns the new FULL edge, length len(live)+2.
    """
    b0 = BOUNDARY[v]
    if not live:
        return (b0,)
    out = [b0, PHI[prev][b0]]
    last = out[1]
    for order in range(2, len(live) + 2):
        last = PHI[live[order - 2]][last]
        out.append(last)
    return tuple(out)


def force_live(live, tail, rows):
    """Force `rows` symbols.  Returns (cont, states) with states[t] the LIVE
    state just before row t (states[0] is `live` itself)."""
    prev = BOUNDARY[live[0]]
    cont = []
    states = []
    cur = live
    for _ in range(rows):
        states.append(cur)
        hit = None
        for v in range(4):
            nf = append_live(cur, prev, v)
            if nf[-1] == tail:
                if hit is not None:
                    raise AssertionError("forcing not deterministic")
                hit = (v, nf[:-1])
        if hit is None:
            raise AssertionError("no legal forced symbol")
        v, cur = hit
        cont.append(v)
        prev = v
    return cont, states


def hc_run(prev, cont):
    p = prev
    for i, v in enumerate(cont):
        if v not in (1, 2) or (p == 1 and v == 1):
            return i
        p = v
    return len(cont)


# --- agreement metrics (identical to estate_family_analysis) ----------------
def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def lcs(a, b):
    n = 0
    for x, y in zip(reversed(a), reversed(b)):
        if x != y:
            break
        n += 1
    return n


def agree(a, b, alignment):
    return lcp(a, b) if alignment == "prefix" else lcs(a, b)


def pctl(data, p):
    if not data:
        return 0.0
    data = sorted(data)
    k = (len(data) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(data) - 1)
    return data[lo] + (data[hi] - data[lo]) * (k - lo)


# --- anchored-state tables --------------------------------------------------
def anchor_row(survival, anchor):
    if anchor == "R0":
        return 0
    back = {"K0": 0, "K1": 1, "K2": 2}[anchor]
    row = survival - back
    return row if row >= 0 else None


def build(cells, report):
    """anchored[(n,c,arm,anchor)] = list of (row, live state); nulls likewise.

    Two null populations are built:
      nulls      -- typical states anchored at THEIR OWN killing row (prereg §2)
      rownulls   -- typical states forced to a REQUESTED absolute row, indexed
                    rownulls[(n,c,arm)][row].  This is the disconfirming
                    control for Q2: it holds the number of forced rows fixed,
                    so a separation that survives it cannot be an artifact of
                    extremal states simply having been forced further.
    """
    ne_cells = (json.loads(NE_CENSUS.read_text())
                if NE_CENSUS.exists() else {})
    if HC_EXTEND.exists():
        # the extension carries BOTH the cell and its near-extremal pools
        for k, v in json.loads(HC_EXTEND.read_text()).items():
            cells[k] = v
            ne_cells[k] = v
    ne_small = {}
    extremal = {}
    nulls = {}
    ne_nulls = {}
    rownulls = {}
    ctrl2 = ctrl3 = 0
    excluded = {a: 0 for a in ANCHORS}
    for arm in ARMS:
        for c in CS:
            for n in NS:
                key = f"n{n}_c{c}_{arm}"
                if key not in cells:
                    continue
                cell = cells[key]
                rows = cell["rows"]
                for e in cell["extremal"]:
                    live0 = tuple(e["live_state"])
                    # control 2: stored full_edge[:-1] == stored live_state
                    assert tuple(e["full_edge"])[:-1] == live0, key
                    assert len(live0) == 2 * n - 1, (key, len(live0))
                    cont, states = force_live(live0, c, rows)
                    s = hc_run(BOUNDARY[live0[0]], cont)
                    # control 3: re-forcing reproduces the stored record
                    assert s == e["survival"], (key, s, e["survival"])
                    stored = e["continuation"]
                    assert cont[:len(stored)] == stored, key
                    ctrl3 += 1
                    ctrl2 += 1
                    for anchor in ANCHORS:
                        t = anchor_row(s, anchor)
                        if t is None or t >= len(states):
                            excluded[anchor] += 1
                            continue
                        st = states[t]
                        # control 5
                        assert len(st) == 2 * n + t - 1, (key, anchor, len(st))
                        extremal.setdefault((n, c, arm, anchor), []).append((t, st))
                bank = {}
                msurv = cell["max_survival"]
                for tstate in cell["typical_sample"]:
                    live0 = tuple(tstate)
                    cont, states = force_live(live0, c, rows)
                    s = hc_run(BOUNDARY[live0[0]], cont)
                    for t, st in enumerate(states):
                        bank.setdefault(t, []).append(st)
                    for anchor in ANCHORS:
                        t = anchor_row(s, anchor)
                        if t is None or t >= len(states):
                            continue
                        nulls.setdefault((n, c, arm, anchor), []).append(states[t])
                rownulls[(n, c, arm)] = bank
                nec = ne_cells.get(key)
                if nec is not None:
                    for anchor in ("K0", "K1", "K2"):
                        pool = [tuple(x) for x in nec[f"ne_{anchor}"]]
                        if len(pool) >= NE_MIN:
                            ne_nulls[(n, c, arm, anchor)] = pool
                        else:
                            ne_small[(n, c, arm, anchor)] = len(pool)
    report["control2_state_records"] = ctrl2
    report["control3_reforced"] = ctrl3
    report["anchor_excluded_extremal"] = excluded
    report["ne_cells_usable"] = len(ne_nulls)
    report["ne_cells_too_small"] = ne_small
    return extremal, nulls, ne_nulls, rownulls


# --- Q1 / Q2 ---------------------------------------------------------------
def q1(extremal, nulls, ne_nulls, rownulls, report, verbose=True):
    """Returns table[key] = (frac_own, frac_row, rows).

    frac_own uses the preregistered null (typical at its own killing row);
    frac_row uses the row-matched null (typical forced to the SAME absolute row
    as the extremal state it is compared against).
    """
    table = {}
    for stride in STRIDES:
        for arm in ARMS:
            for c in CS:
                for anchor in ANCHORS:
                    for alignment in ALIGNMENTS:
                        rows = []
                        for n in NS:
                            if n + stride not in NS:
                                continue
                            A = extremal.get((n, c, arm, anchor))
                            B = extremal.get((n + stride, c, arm, anchor))
                            T = nulls.get((n + stride, c, arm, anchor))
                            bank = rownulls.get((n + stride, c, arm), {})
                            if not A or not B or not T:
                                continue
                            Aa = max(agree(a, b, alignment)
                                     for _, a in A for _, b in B)
                            Ab = pctl([agree(a, t, alignment)
                                       for _, a in A for t in T], 0.95)
                            # row-matched null: for each extremal b at n+stride,
                            # draw the null from typical states forced to b's row
                            rn = [agree(a, t, alignment)
                                  for _, a in A
                                  for tb, _ in B
                                  for t in bank.get(tb, ())]
                            Ar = pctl(rn, 0.95) if rn else None
                            NE = ne_nulls.get((n + stride, c, arm, anchor))
                            ne = ([agree(a, t, alignment) for _, a in A for t in NE]
                                  if NE else [])
                            An = pctl(ne, 0.95) if ne else None
                            rows.append((n, Aa, Ab, Aa - Ab,
                                         None if Ar is None else Aa - Ar,
                                         None if An is None else Aa - An,
                                         len(NE) if NE else 0))
                        if not rows:
                            continue
                        frac = sum(1 for r in rows if r[3] >= 2) / len(rows)
                        have = [r for r in rows if r[4] is not None]
                        frac_row = (sum(1 for r in have if r[4] >= 2) / len(have)
                                    if have else None)
                        haven = [r for r in rows if r[5] is not None]
                        frac_ne = (sum(1 for r in haven if r[5] >= 2) / len(haven)
                                   if haven else None)
                        table[(stride, arm, c, anchor, alignment)] = (
                            frac, frac_row, rows, frac_ne, len(haven))
    if verbose:
        for stride in STRIDES:
            print(f"\n--- stride {stride} ---")
            print(f"  {'arm':9s} {'c':>2s} {'anchor':7s} {'align':7s} "
                  f"{'own':>5s} {'rowN':>5s} {'neN':>5s} {'nNE':>5s}  "
                  f"per-pair sep (own | row-matched | near-extremal)")
            for k in sorted(table):
                if k[0] != stride:
                    continue
                frac, frac_row, rows, frac_ne, npairs = table[k]
                seps = " ".join(f"{r[3]:+.0f}" for r in rows)
                sepr = " ".join("na" if r[4] is None else f"{r[4]:+.0f}"
                                for r in rows)
                sepn = " ".join("na" if r[5] is None else f"{r[5]:+.0f}"
                                for r in rows)
                fr = "  na " if frac_row is None else f"{frac_row:5.2f}"
                fn = "  na " if frac_ne is None else f"{frac_ne:5.2f}"
                print(f"  {k[1]:9s} {k[2]:>2d} {k[3]:7s} {k[4]:7s} "
                      f"{frac:5.2f} {fr} {fn} {npairs:5d}  "
                      f"[{seps} | {sepr} | {sepn}]")
    return table


def q2(table, report):
    """Does a kill anchor beat the row-0 control by >= 0.30 anywhere?"""
    gains = []
    for key, val in table.items():
        stride, arm, c, anchor, alignment = key
        frac, frac_row = val[0], val[1]
        if anchor == "R0":
            continue
        base = table.get((stride, arm, c, "R0", alignment))
        if base is None:
            continue
        gains.append((frac - base[0], stride, arm, c, anchor, alignment,
                      frac, base[0], frac_row, base[1], val[3], base[3]))
    gains.sort(reverse=True)
    report["q2_best_gain"] = gains[0] if gains else None
    return gains


# --- Q3 ---------------------------------------------------------------------
def q3(extremal, report):
    out = {}
    for stride in STRIDES:
        for arm in ARMS:
            for c in CS:
                for anchor in ANCHORS:
                    o1 = o2 = tot = 0
                    for n in NS:
                        if n + stride not in NS:
                            continue
                        A = extremal.get((n, c, arm, anchor))
                        B = extremal.get((n + stride, c, arm, anchor))
                        if not A or not B:
                            continue
                        tot += 1
                        if any(b[:len(a)] == a
                               for _, a in A for _, b in B if len(b) >= len(a)):
                            o1 += 1
                        if any(b[-len(a):] == a
                               for _, a in A for _, b in B if len(b) >= len(a)):
                            o2 += 1
                    if tot:
                        out[(stride, arm, c, anchor)] = (o1 / tot, o2 / tot, tot)
    return out


def main():
    cells = json.loads(CENSUS.read_text())
    report = {}
    print(f"loaded {len(cells)} cells from {CENSUS.name}")
    extremal, nulls, ne_nulls, rownulls = build(cells, report)
    print(f"controls 2/3/5: {report['control3_reforced']} extremal records "
          f"re-forced from the row-0 live state, all reproduce the stored "
          f"survival and continuation; lengths as predicted. PASS")
    print(f"anchor exclusions (extremal, survival too short): "
          f"{report['anchor_excluded_extremal']}")
    nsz = {a: sum(len(v) for k, v in nulls.items() if k[3] == a) for a in ANCHORS}
    print(f"null population sizes per anchor: {nsz}")
    print(f"NEAR-EXTREMAL null (exhaustive, krow_ne_census.json): "
          f"{report['ne_cells_usable']} cells with >= {NE_MIN} states; "
          f"{len(report['ne_cells_too_small'])} cells too small to use "
          f"(sizes {sorted(set(report['ne_cells_too_small'].values()))})")

    print("\n" + "=" * 78)
    print("Q1: family at a survival-anchored row (threshold frac >= 0.70)")
    print("=" * 78)
    table = q1(extremal, nulls, ne_nulls, rownulls, report)
    best = max((v[0], k) for k, v in table.items())
    bestk = max((v[0], k) for k, v in table.items() if k[3] != "R0")
    bestr = max((v[1], k) for k, v in table.items()
                if k[3] != "R0" and v[1] is not None)
    bestn = max((v[3], k) for k, v in table.items()
                if k[3] != "R0" and v[3] is not None)
    ctrl = {}
    for k, v in table.items():
        if k[3] == "R0":
            ctrl[k[0]] = max(ctrl.get(k[0], 0.0), v[0])
    print(f"\n  R0 CONTROL best fraction by stride (prereg control 1 expects "
          f"0.20/0.22/0.29 for strides 1/2/4): "
          f"{ {k: round(v, 2) for k, v in sorted(ctrl.items())} }")
    print(f"  best over ALL cells        = {best[0]:.2f} at {best[1]}")
    print(f"  best over KILL anchors only= {bestk[0]:.2f} at {bestk[1]}")
    print(f"  best KILL anchor, ROW-MATCHED null = {bestr[0]:.2f} at {bestr[1]}")
    print(f"  best KILL anchor, NEAR-EXTREMAL null = {bestn[0]:.2f} at {bestn[1]}")
    print(f"  Q1 verdict: "
          f"{'FAMILY' if bestk[0] >= 0.70 else 'KILL FIRED (no family)'}")

    print("\n" + "=" * 78)
    print("Q2: does a kill anchor beat row 0 by >= 0.30?")
    print("=" * 78)
    gains = q2(table, report)
    for g in gains[:8]:
        fr = "na" if g[8] is None else f"{g[8]:.2f}"
        br = "na" if g[9] is None else f"{g[9]:.2f}"
        ne = "na" if g[10] is None else f"{g[10]:.2f}"
        print(f"  gain={g[0]:+.2f}  stride={g[1]} arm={g[2]} c={g[3]} "
              f"anchor={g[4]} align={g[5]}  (own-null frac {g[6]:.2f} vs R0 "
              f"{g[7]:.2f}; ROW-MATCHED {fr} vs R0 {br}; NEAR-EXTREMAL {ne})")
    print(f"  Q2 verdict (prereg null): "
          f"{'CONVERGENCE' if gains and gains[0][0] >= 0.30 else 'KILL FIRED'}")
    rgains = [(g[8] - g[9], g) for g in gains
              if g[8] is not None and g[9] is not None]
    rgains.sort(reverse=True, key=lambda x: x[0])
    if rgains:
        top = rgains[0]
        print(f"  Q2 under the ROW-MATCHED null: best gain={top[0]:+.2f} at "
              f"stride={top[1][1]} arm={top[1][2]} c={top[1][3]} "
              f"anchor={top[1][4]} align={top[1][5]} -> "
              f"{'CONVERGENCE SURVIVES' if top[0] >= 0.30 else 'ARTEFACT'}")

    print("\n" + "=" * 78)
    print("Q3: fixed operation at the anchor (o1 prefix-extend, o2 suffix-extend)")
    print("=" * 78)
    o = q3(extremal, report)
    for k in sorted(o):
        f1, f2, tot = o[k]
        if f1 or f2:
            print(f"  stride={k[0]} arm={k[1]} c={k[2]} anchor={k[3]}: "
                  f"o1={f1:.2f} o2={f2:.2f} (n={tot})")
    bo = max(max(v[0], v[1]) for k, v in o.items() if k[3] != "R0")
    print(f"  best o1/o2 over kill anchors = {bo:.2f}; "
          f"{'FAMILY' if bo >= 0.70 else 'KILL FIRED'}")


if __name__ == "__main__":
    main()
