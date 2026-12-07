#!/usr/bin/env python3
"""2-row forcing embedding of live states, level n -> level n+1 (preregistered).

Implements fembed_PREREG.md.  Everything is recomputed from `enumerate_leaves`
and `force_live`; nothing is read from estate_census.json or krow_hc_extend.json.

Writes fembed_lemma.json.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from estate_family_census import enumerate_leaves  # noqa: E402
from krow_analysis import BOUNDARY, force_live, hc_run  # noqa: E402

CS = (2, 3)
PLAN = [("all", range(10, 18)), ("hardcore", range(10, 27))]


def survival_of(live, c, rows):
    """Survival of a live state, recomputed from the state alone.

    `hc_run` returns `len(cont)` when nothing kills the run inside the window,
    so a survival equal to `rows` is a SATURATED value, not a measurement, and
    would silently understate every max below.  Refuse it rather than report it.
    """
    cont, states = force_live(live, c, rows)
    s = hc_run(BOUNDARY[live[0]], cont)
    assert s < rows, ("survival saturated the window", rows, s)
    return s, cont, states


def selftest_invariant(n=12, arm="hardcore", c=2, rows=20):
    """Claim 2's mechanism: `prev == BOUNDARY[live[0]]` is preserved by forcing,
    so restarting hc_run at states[t] reads the parent's continuation shifted by
    t with the correct prev.  If this fails, claim 2 is data, not a theorem."""
    leaves, _ = enumerate_leaves(n, arm)
    checked = 0
    for L in leaves:
        cont, states = force_live(L, c, rows)
        for t, St in enumerate(states):
            assert BOUNDARY[St[0]] == (BOUNDARY[L[0]] if t == 0 else cont[t - 1])
            sub, _ = force_live(St, c, rows - t)
            assert tuple(sub) == tuple(cont[t:]), (t, sub, cont[t:])
        checked += 1
    return checked


def level(n, arm):
    """{live_state: representative word} at level n."""
    leaves, _ = enumerate_leaves(n, arm)
    return {k: tuple(v["word"]) for k, v in leaves.items()}


def cell(n, c, arm, lv):
    """lv: dict level -> {live: word}, must contain n, n+1, n+2."""
    t0 = time.perf_counter()
    src, tgt1, tgt2 = lv[n], lv[n + 1], lv[n + 2]
    rows = n + 8

    # survival of every level-(n+1) and level-(n+2) state, for parts A/B/E.
    surv1 = {L: survival_of(L, c, rows)[0] for L in tgt1}
    surv2 = {L: survival_of(L, c, rows)[0] for L in tgt2}

    m_n1, m_n2 = max(surv1.values()), max(surv2.values())

    n_ge2 = n_ge4 = 0
    # counts are counted in full; the witness LISTS are what is capped at 5.
    # Reporting len(witnesses) as the count would understate a >5 failure.
    n_bad_A = n_bad_A_surv = n_bad_B = n_bad_B_surv = 0
    bad_A, bad_A_surv, bad_B, bad_B_surv = [], [], [], []
    image1 = Counter()
    m_n = -1
    witness = None
    for L, word in src.items():
        s, _cont, states = survival_of(L, c, rows)
        m_n = max(m_n, s)
        if s < 2:
            continue
        n_ge2 += 1
        L2 = states[2]
        assert len(L2) == 2 * (n + 1) - 1, (n, len(L2))
        image1[L2] += 1
        if L2 not in tgt1:
            n_bad_A += 1
            if len(bad_A) < 5:
                bad_A.append({"live": list(L), "word": list(word),
                              "survival": s, "image": list(L2)})
        elif surv1[L2] != s - 2:
            n_bad_A_surv += 1
            if len(bad_A_surv) < 5:
                bad_A_surv.append({"word": list(word), "survival": s,
                                   "image_survival": surv1[L2]})
        if s >= 4:
            n_ge4 += 1
            L4 = states[4]
            assert len(L4) == 2 * (n + 2) - 1
            if L4 not in tgt2:
                n_bad_B += 1
                if len(bad_B) < 5:
                    bad_B.append({"word": list(word), "survival": s})
            elif surv2[L4] != s - 4:
                n_bad_B_surv += 1
                if len(bad_B_surv) < 5:
                    bad_B_surv.append({"word": list(word), "survival": s,
                                       "image_survival": surv2[L4]})

    # F: witness word pair for one extremal source state.
    for L, word in src.items():
        s, _, states = survival_of(L, c, rows)
        if s == m_n and s >= 2:
            L2 = states[2]
            witness = {
                "source_survival": s,
                "source_word": list(word),
                "image_word": list(tgt1[L2]) if L2 in tgt1 else None,
                "image_realizable": L2 in tgt1,
                "image_word_extends_source": (
                    L2 in tgt1 and tuple(tgt1[L2])[:len(word)] == word),
            }
            break

    coll = Counter(image1.values())
    out = {
        "n": n, "c": c, "arm": arm,
        "states_n": len(src), "states_n1": len(tgt1), "states_n2": len(tgt2),
        "m_n": m_n, "m_n1": m_n1, "m_n2": m_n2,
        "gamma_n": (n + 2) - m_n, "gamma_n1": (n + 3) - m_n1,
        # A
        "A_checked": n_ge2,
        "A_unrealizable": n_bad_A, "A_witnesses": bad_A,
        "A_survival_mismatch": n_bad_A_surv, "A_surv_witnesses": bad_A_surv,
        # B
        "B_checked": n_ge4,
        "B_unrealizable": n_bad_B, "B_witnesses": bad_B,
        "B_survival_mismatch": n_bad_B_surv, "B_surv_witnesses": bad_B_surv,
        # C
        "C_image_size": len(image1),
        "C_injective": len(image1) == n_ge2,
        "C_collision_histogram": {str(k): v for k, v in sorted(coll.items())},
        # D
        "D_coverage": len(image1) / len(tgt1) if tgt1 else None,
        # E
        "E_bound": m_n - 2,
        "E_slack": m_n1 - (m_n - 2),
        # F
        "F_witness": witness,
        "seconds": time.perf_counter() - t0,
    }
    return out


def crosscheck(cells):
    """Cell `n` computes m(n+1) with a window of n+8; cell `n+1` computes the
    same quantity with a window of n+9.  If either window were too short the
    two would disagree, so agreement across every adjacent pair is what rules
    out a silently truncated survival."""
    bad = []
    for k, v in cells.items():
        nxt = f"n{v['n'] + 1}_c{v['c']}_{v['arm']}"
        if nxt in cells and cells[nxt]["m_n"] != v["m_n1"]:
            bad.append((k, v["m_n1"], cells[nxt]["m_n"]))
    return bad


def main():
    path = HERE / "fembed_lemma.json"
    cells = json.loads(path.read_text()) if path.exists() else {}
    print(f"selftest_invariant: {selftest_invariant()} states OK", flush=True)
    for arm, ns in PLAN:
        ns = list(ns)
        lv = {}
        for n in ns:
            for extra in (n, n + 1, n + 2):
                if extra not in lv:
                    lv[extra] = level(extra, arm)
            for c in CS:
                k = f"n{n}_c{c}_{arm}"
                if k in cells:
                    print("skip", k, flush=True)
                    continue
                out = cell(n, c, arm, lv)
                print(
                    f"{k}: |S_n|={out['states_n']} m={out['m_n']}->{out['m_n1']} "
                    f"A={out['A_checked']} badA={out['A_unrealizable']}/"
                    f"{out['A_survival_mismatch']} B={out['B_checked']} "
                    f"badB={out['B_unrealizable']}/{out['B_survival_mismatch']} "
                    f"inj={out['C_injective']} cov={out['D_coverage']:.3f} "
                    f"slack={out['E_slack']} t={out['seconds']:.1f}s",
                    flush=True)
                cells[k] = out
                path.write_text(json.dumps(cells))
            # drop level n once no later n needs it
            lv.pop(n, None)
    bad = crosscheck(cells)
    print(f"crosscheck m(n+1): {'OK' if not bad else bad}", flush=True)
    assert not bad


if __name__ == "__main__":
    main()
