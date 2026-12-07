"""Count-matched null for S1 and S2 of PREREGISTRATION-R-STRUCTURE.md, built correctly.

r_structure.py randomised the null from length 1 and ran out of candidates at length 3,
an artifact of the tiny low-length levels. Here the null is seeded with R itself through
length SEED_LEN (the words of R_m for m <= SEED_LEN, enumerated from the record's forbidden
factors) and randomised from length SEED_LEN + 1 on: candidates at length m are the words
wb with w and (wb)[1:] in the null's length-(m-1) set, and a uniformly random subset of
size |R_m| is kept (default_rng(20260916), the pre-registered seed). A length with fewer
candidates than |R_m| keeps them all; the shortfall is logged and recorded, and the null
is thinner than R from there on.

Only the null columns of S1 (follower-set counts) and S2 (MFF pumping fraction) are
recomputed. The R columns are read from r_structure.json. The measurement functions are
imported from r_structure.py, which has no import-time side effects.

Run from P1:
    uv run --no-project --with numpy python r-structure/r_structure_null.py > r-structure/r_structure_null.log 2>&1
Record: r-structure/r_structure_null.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import r_structure as rs  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "r_structure_null.json"
PRIOR = HERE / "r_structure.json"
SEED_LEN = 13
T0 = time.time()
log = rs.log


def build_seeded_null(counts, forbidden, rng, seed_len, max_len):
    """Returns (lang, mffs, shortfalls). lang[m] and mffs[m] are sorted uint64 arrays."""
    delta, accepting, _ = rs.build_ac(forbidden)
    seed = rs.enumerate_language(delta, accepting, seed_len)
    for m in range(1, seed_len + 1):
        assert len(seed[m]) == counts[m - 1], f"seed level {m}: {len(seed[m])} words, record says {counts[m - 1]}"
    r_mffs = {m: np.sort(np.array([int(f, 2) for f in forbidden if len(f) == m], dtype=np.uint64)) for m in range(1, seed_len + 1)}
    lang, mffs, shortfalls = {}, {}, []
    words = np.zeros(1, dtype=np.uint64)
    for m in range(1, max_len + 1):
        cand = rs.candidates_next(words, m)
        need = counts[m - 1]
        if m <= seed_len:
            words = seed[m]
            keep = np.isin(cand, words)
            assert keep.sum() == len(words), f"seed level {m}: R_{m} is not contained in the candidates of R_{m - 1}"
            mffs[m] = cand[~keep]
            assert np.array_equal(mffs[m], r_mffs[m]), f"seed level {m}: MFFs differ from the record"
        elif len(cand) < need:
            shortfalls.append({"length": m, "candidates": int(len(cand)), "needed": int(need), "shortfall": int(need - len(cand))})
            log(f"SHORTFALL at length {m}: {len(cand)} candidates < |R_{m}| = {need}, short by {need - len(cand)}; keeping all candidates")
            words, mffs[m] = cand, cand[:0]
        else:
            words, mffs[m] = rs.draw_subset(rng, cand, need)
        lang[m] = words
    return lang, mffs, shortfalls


def check_null(lang, mffs, max_len):
    """Factor-closure and MFF minimality by direct check; the MFFs must regenerate every level."""
    for m in range(2, max_len + 1):
        prev = lang[m - 1]
        mask = np.uint64((1 << (m - 1)) - 1)
        for arr in (lang[m], mffs[m]):
            if len(arr):
                assert np.isin(arr >> np.uint64(1), prev).all() and np.isin(arr & mask, prev).all()
        assert not np.isin(mffs[m], lang[m]).any()
    strs = [rs.to_str(w, m) for m in sorted(mffs) for w in mffs[m].tolist()]
    delta, accepting, _ = rs.build_ac(strs)
    regen = rs.enumerate_language(delta, accepting, max_len)
    for m in range(1, max_len + 1):
        assert np.array_equal(regen[m], lang[m]), f"null MFFs do not regenerate its length-{m} words"
    return strs, delta, accepting


def main():
    rec = json.loads(rs.RECORD.read_text())
    counts, forbidden = rec["counts"], rec["forbidden"]
    assert rec["max_length"] == rs.MAX_LEN and len(counts) == rs.MAX_LEN
    prior = json.loads(PRIOR.read_text())
    r_s1 = {q: {int(p): v for p, v in prior["S1"]["R"][str(q)].items()} for q in rs.QS}
    pump_R = prior["S2"]["pumping_R"]
    for q in rs.QS:
        for p, v in r_s1[q].items():
            assert v["size"] == counts[p - 1], f"r_structure.json S1 R q={q} p={p}: size {v['size']} != |R_p| {counts[p - 1]}"
    assert pump_R["window"] == [rs.PUMP_LO, rs.PUMP_HI]
    log(f"record: {rs.RECORD.name}, {len(forbidden)} MFFs, |R_60| = {counts[-1]}; R columns read from {PRIOR.name}")

    rng = np.random.default_rng(rs.SEED)
    lang, mffs, shortfalls = build_seeded_null(counts, forbidden, rng, SEED_LEN, rs.MAX_LEN)
    strs, delta, accepting = check_null(lang, mffs, rs.MAX_LEN)
    sizes = [int(len(lang[m])) for m in range(1, rs.MAX_LEN + 1)]
    mff_counts = [int(len(mffs[m])) for m in range(1, rs.MAX_LEN + 1)]
    cands = [sizes[m - 1] + mff_counts[m - 1] for m in range(1, rs.MAX_LEN + 1)]
    r_mff_counts = [0] * (rs.MAX_LEN + 1)
    for f in forbidden:
        r_mff_counts[len(f)] += 1
    log(f"null: seeded with R through length {SEED_LEN}, randomised from length {SEED_LEN + 1}, seed {rs.SEED}, defined through length {rs.MAX_LEN}")
    log(f"null: shortfalls: {shortfalls if shortfalls else 'none (|null_m| = |R_m| at every m)'}")
    log(f"null: MFF total {sum(mff_counts)} (R: {len(forbidden)}); its MFFs regenerate its word sets at every length 1..{rs.MAX_LEN}")
    print("m |R_m| |null_m| cand_null mff_R mff_null")
    for m in range(1, rs.MAX_LEN + 1):
        print(f"  {m:2d} {counts[m - 1]:7d} {sizes[m - 1]:7d} {cands[m - 1]:7d} {r_mff_counts[m]:4d} {mff_counts[m - 1]:4d}")

    s1 = {q: rs.follower_counts(lang, q, rs.MAX_LEN - q) for q in rs.QS}
    for q in rs.QS:
        for v in s1[q].values():
            live = v["size"] - v["empty"]
            v["ratio_nonempty"] = (v["N"] - (1 if v["empty"] else 0)) / live if live else None
    log("S1: follower-set counts done for the null; 'empty' = words with no length-q extension (R has none), ratio_nonempty excludes them")
    lines = []
    for q in (16, 8, 12):
        lines.append(f"q={q}: p | |R_p| N_p(R) ratio_R | |null_p| N_p(null) ratio_null empty_null ratio_nonempty")
        for p in sorted(r_s1[q]):
            r, n = r_s1[q][p], s1[q].get(p)
            ns = f"{n['size']:6d} {n['N']:6d} {n['ratio']:.3f} {n['empty']:5d} {n['ratio_nonempty']:.3f}" if n else "   n/a"
            lines.append(f"  {p:2d} | {r['size']:6d} {r['N']:6d} {r['ratio']:.3f} | {ns}")
    s1_text = "\n".join(lines)
    print(s1_text, flush=True)
    lo, hi = rs.S1_WINDOW
    win = list(range(lo, hi + 1))
    null_ratios = [s1[16][p]["ratio"] for p in win]
    r_ratios = [r_s1[16][p]["ratio"] for p in win]
    empty_frac = [s1[16][p]["empty"] / s1[16][p]["size"] for p in win]
    s1_summary = (f"S1 q=16, p={lo}..{hi}: R ratio min={min(r_ratios):.3f} max={max(r_ratios):.3f} (R empty = 0 everywhere); "
                  f"null ratio min={min(null_ratios):.3f} max={max(null_ratios):.3f}, null dead-end fraction {min(empty_frac):.3f}..{max(empty_frac):.3f}; "
                  f"N_{hi}/N_{lo}: R {r_s1[16][hi]['N'] / r_s1[16][lo]['N']:.4f}, null {s1[16][hi]['N'] / s1[16][lo]['N']:.4f}")
    log(s1_summary)

    pump_null = rs.pumping(strs, set(strs), delta, accepting, rs.PUMP_LO, rs.PUMP_HI, rs.MAX_LEN)
    fr, fn = pump_R["fraction"], pump_null["fraction"]
    s2_summary = (f"S2 pumping, MFF lengths {rs.PUMP_LO}..{rs.PUMP_HI}: "
                  f"R {pump_R['n_pumpable_any']}/{pump_R['n_square']} = {round(fr, 4) if fr is not None else None} "
                  f"({pump_R['n_mff_in_window']} MFFs in window); "
                  f"null {pump_null['n_pumpable_any']}/{pump_null['n_square']} = {round(fn, 4) if fn is not None else None} "
                  f"({pump_null['n_mff_in_window']} MFFs in window, {pump_null['n_pumpable_all_occurrences']} pumpable at every occurrence, "
                  f"{pump_null['n_not_pumpable_but_some_pumped_word_forbidden']} not pumpable but some pumped word forbidden)")
    log(s2_summary)
    print("  null per block (square-containing, pumpable): " + ", ".join(f"{v}: ({d['square']}, {d['pumpable']})" for v, d in pump_null["per_block"].items()), flush=True)

    out = {
        "record": prior["record"], "prior_record": PRIOR.name, "seed": rs.SEED, "preregistration": prior["preregistration"],
        "null": {
            "construction": (f"seeded with R itself through length {SEED_LEN} (enumerated from the record's forbidden factors); from length {SEED_LEN + 1} "
                             "candidates wb with w and (wb)[1:] in the length-(m-1) set, uniform subset of size |R_m| via "
                             "default_rng(seed).choice(n_candidates, size, replace=False) on the sorted candidate list; a length with fewer "
                             "candidates than |R_m| keeps them all and is listed under shortfalls"),
            "seeded_through_length": SEED_LEN, "randomised_from_length": SEED_LEN + 1, "defined_through_length": rs.MAX_LEN,
            "shortfalls": shortfalls, "sizes_per_length": sizes, "R_counts": counts, "candidates_per_length": cands,
            "mff_counts_per_length": mff_counts, "mff_total": int(sum(mff_counts)), "R_mff_counts_per_length": r_mff_counts[1:],
            "mffs": strs,
        },
        "S1": {
            "definition": prior["S1"]["definition"],
            "R": {str(q): {str(p): v for p, v in r_s1[q].items()} for q in rs.QS},
            "null": {str(q): {str(p): v for p, v in s1[q].items()} for q in rs.QS},
            "window": [lo, hi], "ratio_36_44_R": r_ratios, "ratio_36_44_null": null_ratios, "empty_fraction_36_44_null": empty_frac,
            "summary": s1_summary,
        },
        "S2": {"window": [rs.PUMP_LO, rs.PUMP_HI], "pumping_R": pump_R, "pumping_null": pump_null, "summary": s2_summary},
        "tables": {"S1": s1_text},
        "runtime_s": time.time() - T0,
    }
    OUT.write_text(json.dumps(out, indent=1))
    log(f"record written: {OUT}")


if __name__ == "__main__":
    main()
