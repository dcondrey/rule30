"""Task 1 (extended prompt set, 2026-09-09 batch): is a single gap-3
eventually impossible, tested with the family-seam strip method?

Reuses experiments/rule30/family-seam/strip_sets.py and verify_strip.py
READ-ONLY as two independent implementations of the width-W sound strip
relation (both exterior-bit choices retained at every micro-update: every
actual right half-plane trajectory projects into a path of this relation,
so emptiness proves non-realizability; survival is only a candidate).
Neither frozen file is edited; only imported.

Gap-letter convention matches strip_sets.py: gap g -> word '0'*g + '1'
(g non-observations then a hit). This is exactly `G = B_001` (gap 2) and
`E`'s two component blocks `B_00001` (gap 4) already used in
RESULTS-family-seam.md.

What this script computes (see docs/rule30/RESULTS-gap3-impossibility.md
for the write-up):

  1. Reproduce the stable gap-2 (S2, 670) and gap-4 (S4, 1021) sets at
     width 20, cross-checked between the two frozen implementations.
  2. Regression: the four known necklaces (1)^inf,(2)^inf,(4)^inf,
     (4,1)^inf must be nonempty fixed points at every tested width.
  3. Onset scan: for g in {1,2,4}, apply g repeatedly from the FULL
     universe U (no assumed prehistory) and after each repetition try a
     single gap-3 block; find the minimal repeat count at which the
     gap-3 continuation goes empty, at widths 20/22/24.
  4. Full reachable-state-graph exploration (all four gap letters,
     content-addressed nodes, exact-cycle detection) seeded at the state
     reached after "long gap-1 regime, then one gap-3", at widths 20 and
     24, to see whether ANY continuation survives forever.
  5. Rule 90 control on the onset scan.
"""
from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FAMILY_SEAM = HERE.parent / "family-seam"
sys.path.insert(0, str(FAMILY_SEAM))
sys.dont_write_bytecode = True

import strip_sets as ss          # noqa: E402  (frozen, read-only import)
import verify_strip as vs        # noqa: E402  (frozen, read-only import)

GAP_WORD = {1: '01', 2: '001', 3: '0001', 4: '00001'}
NODE_CAP = 20000
DEPTH_CAP = 200


def node_key(rows: np.ndarray) -> bytes:
    return np.sort(rows.astype(np.uint32)).tobytes()


def explore(start_rows, width, rule, cap=NODE_CAP, depth_cap=DEPTH_CAP):
    """Exhaustive reachable-state-graph BFS over all 4 gap letters.

    A node is a distinct row-set, content-addressed. An ancestor edge gives
    an immediate cycle; after exploration, a full directed DFS also checks
    cross edges. A depth cutoff is inconclusive, never extinction.
    If the whole reachable component is exhausted with no cycle,
    it is a finite DAG, so by pigeonhole NO infinite letter sequence can
    stay nonempty forever from the start state (an infinite path in a
    finite node set must revisit a node). That is a genuine finite proof
    of "no surviving continuation", given the strip's soundness.
    """
    start_key = node_key(start_rows)
    nodes = {start_key: start_rows}
    parent = {start_key: None}
    depth = {start_key: 0}
    frontier = [start_key]
    max_depth_seen = 0
    edges = {start_key: []}
    depth_limited = False
    while frontier:
        nxt_frontier = []
        for key in frontier:
            rows = nodes[key]
            if len(rows) == 0:
                continue
            d = depth[key]
            if d >= depth_cap:
                depth_limited = True
                continue
            for g in (1, 2, 3, 4):
                child = ss.block(rows, GAP_WORD[g], width, rule)
                if len(child) == 0:
                    continue
                ckey = node_key(child)
                edges[key].append((g, ckey))
                if ckey == key:
                    return dict(verdict='cycle', cycle=[g], depth=d,
                                witness_size=int(len(child)), nodes_explored=len(nodes))
                if ckey in nodes:
                    anc = key
                    path_letters = [g]
                    is_ancestor = False
                    while anc is not None:
                        if anc == ckey:
                            is_ancestor = True
                            break
                        p = parent[anc]
                        if p is None:
                            break
                        anc, letter_used = p
                        path_letters.append(letter_used)
                    if is_ancestor:
                        return dict(verdict='cycle',
                                    cycle=list(reversed(path_letters)),
                                    depth=d + 1, witness_size=int(len(child)),
                                    nodes_explored=len(nodes))
                    continue
                nodes[ckey] = child
                edges[ckey] = []
                parent[ckey] = (key, g)
                depth[ckey] = d + 1
                nxt_frontier.append(ckey)
                max_depth_seen = max(max_depth_seen, d + 1)
                if len(nodes) > cap:
                    return dict(verdict='cap', nodes_explored=len(nodes),
                                max_depth=max_depth_seen)
        frontier = nxt_frontier
    # An edge to an already discovered node need not point to a BFS ancestor.
    # Iterative DFS detects every directed cycle in the recorded graph.
    finished = set()
    for root in nodes:
        if root in finished:
            continue
        stack = [(root, 0, None)]
        active = {root: 0}
        while stack:
            key, pos, incoming = stack[-1]
            if pos == len(edges[key]):
                finished.add(key)
                active.pop(key)
                stack.pop()
                continue
            letter, child = edges[key][pos]
            stack[-1] = (key, pos + 1, incoming)
            if child in active:
                cycle_start = active[child]
                cycle = [item[2] for item in stack[cycle_start + 1:]] + [letter]
                return dict(verdict='cycle', cycle=cycle, depth=depth[key]+1,
                            witness_size=int(len(nodes[child])), nodes_explored=len(nodes))
            if child not in finished:
                active[child] = len(stack)
                stack.append((child, 0, letter))
    if depth_limited:
        return dict(verdict='depth_cap', nodes_explored=len(nodes),
                    max_depth=max_depth_seen)
    return dict(verdict='extinct', nodes_explored=len(nodes),
                max_depth=max_depth_seen)


def stable_sets(width, rule=30):
    rows2, counts2 = ss.fixed_point(width, '001', rule)
    rows4, counts4 = ss.fixed_point(width, '00001', rule)
    trans = vs.tables(width, rule)
    rows2v, counts2v = vs.fixed(width, '001', trans)
    rows4v, counts4v = vs.fixed(width, '00001', trans)
    assert counts2 == counts2v
    assert list(map(int, np.sort(rows2))) == list(map(int, np.sort(rows2v)))
    assert counts4 == counts4v
    assert list(map(int, np.sort(rows4))) == list(map(int, np.sort(rows4v)))
    return rows2, counts2, rows4, counts4, trans


def regression(width, rule, rows2, rows4, trans):
    rows1, counts1 = ss.fixed_point(width, '01', rule)
    rows41, counts41 = ss.fixed_point(width, '0000101', rule)
    ok = all(n > 0 for n in (len(rows1), len(rows2), len(rows4), len(rows41)))
    return dict(ok=ok, period1_size=int(len(rows1)), period1_counts=counts1,
                period2_size=int(len(rows2)), period4_size=int(len(rows4)),
                period_41_size=int(len(rows41)), period_41_counts=counts41)


def onset_scan(width, rule, letter, jmax):
    word = GAP_WORD[letter]
    U = np.arange(1, 1 << width, 2, dtype=np.uint32)
    rows = U
    out = []
    for j in range(jmax + 1):
        p3 = ss.block(rows, GAP_WORD[3], width, rule)
        out.append((j, int(len(rows)), int(len(p3))))
        if len(rows) == 0:
            break
        rows = ss.block(rows, word, width, rule)
    return out


def cross_check_onset_scan(width, rule, letter, jmax):
    """Independent-implementation cross-check of onset_scan."""
    trans = vs.tables(width, rule)
    word = GAP_WORD[letter]
    rows = np.arange(1 << width, dtype=np.uint32)
    rows = rows[rows & 1 == 1]
    out = []
    for j in range(jmax + 1):
        p3 = vs.image(rows, GAP_WORD[3], trans)
        out.append((j, int(len(rows)), int(len(p3))))
        if len(rows) == 0:
            break
        rows = vs.image(rows, word, trans)
    return out


def gap13_candidate(width, rule):
    """The (1)^m 3 (4,1)^inf candidate: single gap-3 applied to the gap-1
    stable set, then repeated (4,1) blocks, checked to a fixed point."""
    rows1, c1 = ss.fixed_point(width, '01', rule)
    Q = ss.block(rows1, GAP_WORD[3], width, rule)
    word41 = GAP_WORD[4] + GAP_WORD[1]
    r = Q
    trace = [int(len(r))]
    for _ in range(24):
        r = ss.block(r, word41, width, rule)
        trace.append(int(len(r)))
        if len(trace) >= 4 and len(set(trace[-4:])) == 1:
            break
    return dict(S1_size=int(len(rows1)), S1_counts=c1, Q_size=int(len(Q)),
                trace_then_41_repeated=trace)


def killed_wide_candidate(rule):
    """The (4,2,4,4,1)^inf candidate: survives width<=22, dies at width 24."""
    cyc = [4, 2, 4, 4, 1]
    word = ''.join(GAP_WORD[g] for g in cyc)
    out = {}
    for width in (16, 18, 20, 22, 24):
        rows, counts = ss.fixed_point(width, word, rule)
        out[str(width)] = dict(size=int(len(rows)), counts=counts)
    return dict(cycle=cyc, word=word, by_width=out)


def rule90_onset_scan(width=12, jmax=6):
    return dict(
        gap2=onset_scan(width, 90, 2, jmax),
        gap4=onset_scan(width, 90, 4, jmax),
    )


def run(width, rule=30):
    t0 = time.time()
    out = {'width': width, 'rule': rule}
    rows2, counts2, rows4, counts4, trans = stable_sets(width, rule)
    out['gap2_counts'] = counts2
    out['gap4_counts'] = counts4
    out['S2_size'] = int(len(rows2))
    out['S4_size'] = int(len(rows4))
    reg = regression(width, rule, rows2, rows4, trans)
    out['regression'] = reg
    if not reg['ok']:
        raise AssertionError(f"REGRESSION FAILURE at width {width}: {reg}")

    onset2 = onset_scan(width, rule, 2, 10)
    onset4 = onset_scan(width, rule, 4, 9)
    onset1 = onset_scan(width, rule, 1, 14)
    out['onset_scan_gap2_then_gap3'] = onset2
    out['onset_scan_gap4_then_gap3'] = onset4
    out['onset_scan_gap1_then_gap3'] = onset1
    onset2_x = cross_check_onset_scan(width, rule, 2, 10)
    onset4_x = cross_check_onset_scan(width, rule, 4, 9)
    assert onset2 == onset2_x, "onset scan (gap2) mismatch between implementations"
    assert onset4 == onset4_x, "onset scan (gap4) mismatch between implementations"
    out['onset_cross_check_ok'] = True

    def first_zero_j(scan):
        for j, before, after in scan:
            if after == 0:
                return j
        return None
    out['min_onset_for_extinction'] = dict(
        gap2=first_zero_j(onset2), gap4=first_zero_j(onset4), gap1=first_zero_j(onset1))

    # mixed one-letter precursors
    U = np.arange(1, 1 << width, 2, dtype=np.uint32)
    mix24 = ss.block(ss.block(U, GAP_WORD[2], width, rule), GAP_WORD[4], width, rule)
    p_mix24 = ss.block(mix24, GAP_WORD[3], width, rule)
    mix42 = ss.block(ss.block(U, GAP_WORD[4], width, rule), GAP_WORD[2], width, rule)
    p_mix42 = ss.block(mix42, GAP_WORD[3], width, rule)
    out['mixed_2_4_then_3'] = dict(after_24=int(len(mix24)), after_24_3=int(len(p_mix24)),
                                    after_42=int(len(mix42)), after_42_3=int(len(p_mix42)))

    out['seconds'] = time.time() - t0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--widths', type=int, nargs='+', default=[20, 22, 24])
    args = ap.parse_args()
    results = {}
    for w in args.widths:
        print(f"=== width {w} rule 30 ===", flush=True)
        res = run(w, 30)
        results[str(w)] = res
        summary = {k: v for k, v in res.items()
                   if k not in ('gap2_counts', 'gap4_counts', 'regression')}
        print(json.dumps(summary, indent=2))

    print("=== rule 90 control (width 12) ===", flush=True)
    r90 = rule90_onset_scan()
    print(json.dumps(r90, indent=2))
    results['rule90_control_width12'] = r90

    print("=== gap-1-regime + single-gap-3 -> (4,1) candidate ===", flush=True)
    for w in (20, 22, 24):
        cand = gap13_candidate(w, 30)
        results[f'gap13_candidate_width{w}'] = cand
        print(w, json.dumps({k: v for k, v in cand.items() if k != 'S1_counts'}))

    print("=== reachable-state exploration after gap1-regime + single gap-3 ===", flush=True)
    for w in (20, 22, 24):
        rows1, _ = ss.fixed_point(w, '01', 30)
        Q = ss.block(rows1, GAP_WORD[3], w, 30)
        res = explore(Q, w, 30) if len(Q) else dict(verdict='extinct-immediately')
        results[f'explore_after_1regime_then_3_width{w}'] = res
        print(w, res)

    print("=== (4,2,4,4,1)^inf candidate: survives narrow widths, killed at 24 ===", flush=True)
    killed = killed_wide_candidate(30)
    results['killed_wide_candidate'] = killed
    print(json.dumps(killed, indent=2))

    (HERE / "gap3-probe-results.json").write_text(json.dumps(results, indent=2) + '\n')
    print("wrote", HERE / "gap3-probe-results.json")


if __name__ == '__main__':
    main()
