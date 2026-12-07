"""S1, S2, S3 of PREREGISTRATION-R-STRUCTURE.md.

Input: uc/r1-hardcore/r_exact_language_m60.json only (counts, minimal forbidden
factors through length 60, the words of R_60). Run from P1:
    uv run --no-project --with numpy python r-structure/r_structure.py > r-structure/r_structure.log 2>&1
Record: r-structure/r_structure.json.

Nulls. "null_prereg" is the pre-registered construction verbatim (uniform subset of the
candidates at every length, seed 20260916, stop when candidates run out). It stops at
length 2 and a 200-seed survey shows it never passes length 20, so a supplementary
"null_bt" is also built: same draw, same seed on a fresh generator, plus one-step
lookahead with bounded retries and backtracking so that the language reaches length 60.
null_bt is post hoc and is labelled as such everywhere.
"""
import json
import math
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P1 = HERE.parent
RECORD = P1 / "uc" / "r1-hardcore" / "r_exact_language_m60.json"
OUT = HERE / "r_structure.json"
SEED = 20260916
SURVEY_SEEDS = 200
MAX_LEN = 60
QS = (8, 12, 16)
LS = (2, 5, 13, 30, 48, 60)
BLOCKS = ("01", "001", "00001", "1010000")
PUMP_LO, PUMP_HI = 35, 53
GATE = {2: 0.6942, 5: 0.6174}
S1_WINDOW = (36, 44)
BT_PER_LEVEL = 6
BT_BUDGET = 30000
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- Aho-Corasick
def build_ac(patterns):
    """Complete DFA over {0,1}: delta (n,2), accepting (n), depth (n). State 0 is the root."""
    child = [[-1, -1]]
    is_end = [False]
    depth = [0]
    for pat in patterns:
        node = 0
        for ch in pat:
            b = ord(ch) - 48
            nxt = child[node][b]
            if nxt < 0:
                nxt = len(child)
                child.append([-1, -1])
                is_end.append(False)
                depth.append(depth[node] + 1)
                child[node][b] = nxt
            node = nxt
        is_end[node] = True
    n = len(child)
    child = np.array(child, dtype=np.int64)
    delta = np.full((n, 2), -1, dtype=np.int64)
    fail = np.zeros(n, dtype=np.int64)
    accepting = np.array(is_end, dtype=bool)
    queue = [0]
    head = 0
    while head < len(queue):
        node = queue[head]
        head += 1
        for b in (0, 1):
            c = child[node, b]
            if c >= 0:
                fail[c] = 0 if node == 0 else delta[fail[node], b]
                if accepting[fail[c]]:
                    accepting[c] = True
                delta[node, b] = c
                queue.append(c)
            else:
                delta[node, b] = 0 if node == 0 else delta[fail[node], b]
    return delta, accepting, np.array(depth, dtype=np.int64)


def is_forbidden(word, delta, accepting):
    s = 0
    for ch in word:
        s = delta[s, ord(ch) - 48]
        if accepting[s]:
            return True
    return False


def enumerate_language(delta, accepting, max_len):
    """m -> sorted uint64 array of the words of length m avoiding the patterns (MSB = first symbol)."""
    words = np.zeros(1, dtype=np.uint64)
    states = np.zeros(1, dtype=np.int64)
    out = {}
    for m in range(1, max_len + 1):
        w2 = words << np.uint64(1)
        nw = np.concatenate([w2, w2 | np.uint64(1)])
        ns = np.concatenate([delta[states, 0], delta[states, 1]])
        keep = ~accepting[ns]
        nw, ns = nw[keep], ns[keep]
        order = np.argsort(nw, kind="stable")
        words, states = nw[order], ns[order]
        out[m] = words
    return out


def to_str(w, m):
    return format(int(w), f"0{m}b")


# ---------------------------------------------------------------- null languages
def candidates_next(words, m):
    """Sorted candidates at length m: wb with w and (wb)[1:] in the sorted length-(m-1) array `words`."""
    w2 = words << np.uint64(1)
    ext = np.concatenate([w2, w2 | np.uint64(1)])
    if m == 1:
        return np.sort(ext)
    suf = ext & np.uint64((1 << (m - 1)) - 1)
    pos = np.minimum(np.searchsorted(words, suf), len(words) - 1)
    return np.sort(ext[words[pos] == suf])


def draw_subset(rng, cand, need):
    keep = np.zeros(len(cand), dtype=bool)
    keep[rng.choice(len(cand), size=need, replace=False)] = True
    return cand[keep], cand[~keep]


def build_null(counts, rng, max_len, quiet=False):
    """Pre-registered construction. Returns (lang, mffs_by_len, stop_len or None)."""
    lang, mffs, stop = {}, {}, None
    words = np.zeros(1, dtype=np.uint64)
    for m in range(1, max_len + 1):
        cand = candidates_next(words, m)
        need = counts[m - 1]
        if len(cand) < need:
            stop = m
            if not quiet:
                log(f"null_prereg: length {m} has {len(cand)} candidates < |R_{m}| = {need}; stopping at length {m - 1}")
            break
        words, mffs[m] = draw_subset(rng, cand, need)
        lang[m] = words
    return lang, mffs, stop


def build_null_backtracking(counts, rng, max_len, per_level, budget):
    """Supplementary construction: the same uniform draw, with one-step lookahead, bounded retries and backtracking."""
    lang = {0: np.zeros(1, dtype=np.uint64)}
    mffs = {}
    cand = {1: candidates_next(lang[0], 1)}
    attempts = {}
    draws = backtracks = deepest = 0
    m = 1
    while 1 <= m <= max_len:
        need = counts[m - 1]
        if draws >= budget:
            break
        if attempts.get(m, 0) >= per_level or len(cand[m]) < need:
            attempts[m] = 0
            m -= 1
            backtracks += 1
            continue
        attempts[m] = attempts.get(m, 0) + 1
        draws += 1
        lang[m], mffs[m] = draw_subset(rng, cand[m], need)
        deepest = max(deepest, m)
        if m < max_len:
            cand[m + 1] = candidates_next(lang[m], m + 1)
            if len(cand[m + 1]) < counts[m]:
                continue
        m += 1
    top = max_len if m > max_len else max(m - 1, 0)
    stats = {"draws": draws, "backtracks": backtracks, "deepest_level_drawn": deepest, "per_level": per_level, "budget": budget,
             "exhausted": m <= 0, "budget_hit": draws >= budget and m <= max_len}
    return {k: lang[k] for k in range(1, top + 1)}, {k: mffs[k] for k in range(1, top + 1)}, (None if top == max_len else top + 1), stats


# ---------------------------------------------------------------- S1
def follower_counts(lang, q, p_max):
    res = {}
    for p in range(2, p_max + 1):
        n = p + q
        if n not in lang or p not in lang:
            break
        W = lang[n]
        pre = W >> np.uint64(q)
        suf = (W & np.uint64((1 << q) - 1)).astype(np.uint32)
        upre, starts = np.unique(pre, return_index=True)
        ends = np.append(starts[1:], len(W))
        seen = set()
        for s, e in zip(starts.tolist(), ends.tolist()):
            seen.add(suf[s:e].tobytes())
        n_empty = len(lang[p]) - len(upre)
        N = len(seen) + (1 if n_empty > 0 else 0)
        n_ext = len(lang[p]) - n_empty
        res[p] = {"N": N, "size": int(len(lang[p])), "ratio": N / len(lang[p]), "empty": int(n_empty),
                  "N_nonempty": len(seen), "ratio_extendable": (len(seen) / n_ext) if n_ext else None}
    return res


# ---------------------------------------------------------------- S2
def rotations(v):
    return sorted({v[i:] + v[:i] for i in range(len(v))})


def pumping(mff_strs, mff_set, delta, accepting, lo, hi, max_len):
    """For MFFs f with lo <= |f| <= hi: does f contain a square of a rotation of a block, and is some pumped word an MFF."""
    per_block = {v: {"square": 0, "pumpable": 0} for v in BLOCKS}
    n_sq = n_pump = n_all = n_forb_only = 0
    examples = []
    undecidable = 0
    for f in mff_strs:
        if not (lo <= len(f) <= hi):
            continue
        has_sq = any_pump = any_forb = False
        all_pump = True
        blocks_hit, blocks_pump = set(), set()
        for v in BLOCKS:
            for r in rotations(v):
                sq = r + r
                i = f.find(sq)
                while i >= 0:
                    if len(f) + len(r) > max_len:
                        undecidable += 1
                        i = f.find(sq, i + 1)
                        continue
                    has_sq = True
                    blocks_hit.add(v)
                    pumped = f[:i] + r * 3 + f[i + 2 * len(r):]
                    if pumped in mff_set:
                        any_pump = True
                        blocks_pump.add(v)
                        if len(examples) < 12:
                            examples.append({"f": f, "block": r, "pos": i, "pumped": pumped})
                    else:
                        all_pump = False
                        if is_forbidden(pumped, delta, accepting):
                            any_forb = True
                    i = f.find(sq, i + 1)
        if has_sq:
            n_sq += 1
            for v in blocks_hit:
                per_block[v]["square"] += 1
            for v in blocks_pump:
                per_block[v]["pumpable"] += 1
            if any_pump:
                n_pump += 1
                if all_pump:
                    n_all += 1
            elif any_forb:
                n_forb_only += 1
    return {
        "window": [lo, hi],
        "n_mff_in_window": sum(1 for f in mff_strs if lo <= len(f) <= hi),
        "n_square": n_sq,
        "n_pumpable_any": n_pump,
        "n_pumpable_all_occurrences": n_all,
        "n_not_pumpable_but_some_pumped_word_forbidden": n_forb_only,
        "fraction": (n_pump / n_sq) if n_sq else None,
        "per_block": per_block,
        "occurrences_skipped_pumped_length_exceeds_record": undecidable,
        "examples": examples,
    }


# ---------------------------------------------------------------- S3
def compact_graph(succ, keep):
    """Successor arrays over the kept states, renumbered 0..k-1; a removed edge points at the sentinel k."""
    idx = np.nonzero(keep)[0]
    k = len(idx)
    remap = np.full(len(keep), -1, dtype=np.int64)
    remap[idx] = np.arange(k)
    s = np.where(succ[idx] >= 0, remap[np.maximum(succ[idx], 0)], -1)
    s = np.where(s >= 0, s, k)
    return s[:, 0], s[:, 1], remap, k


def sft_counts(succ, non_accepting, horizon):
    """Number of length-n words of the SFT (paths from the root over non-accepting states), n = 1..horizon, as floats."""
    u0, u1, remap, k = compact_graph(succ, non_accepting)
    y = np.zeros(k + 1)
    y[remap[0]] = 1.0
    counts = []
    for _ in range(horizon):
        y = np.bincount(u0, weights=y[:k], minlength=k + 1) + np.bincount(u1, weights=y[:k], minlength=k + 1)
        y[k] = 0.0
        counts.append(float(y.sum()))
    return counts


def spectral_radius(patterns, expected_counts=None, horizon=600, dense_check_max=2500, max_iter=60000, tol=1e-12):
    delta, accepting, _ = build_ac(patterns)
    n = len(accepting)
    succ = np.where(accepting[delta], -1, delta)
    succ[accepting] = -1
    check = {}
    if expected_counts is not None:
        L = max(len(f) for f in patterns)
        cnt = sft_counts(succ, ~accepting, horizon)
        agree = [int(cnt[i]) == expected_counts[i] for i in range(min(L, len(expected_counts)))]
        check["sft_counts_agree_through_L"] = all(agree)
        check["sft_count_log2_ratio_at"] = {str(nn): math.log2(cnt[nn - 1] / cnt[nn - 2]) for nn in (L, 2 * L, 5 * L, horizon) if 2 <= nn <= horizon}
        assert all(agree), f"SFT of the MFFs of length <= {L} does not reproduce the language counts through {L}"
    alive = ~accepting
    passes = 0
    while True:
        ok0 = (succ[:, 0] >= 0) & alive[np.maximum(succ[:, 0], 0)]
        ok1 = (succ[:, 1] >= 0) & alive[np.maximum(succ[:, 1], 0)]
        new_alive = alive & (ok0 | ok1)
        passes += 1
        if np.array_equal(new_alive, alive):
            break
        alive = new_alive
    s0, s1, _, m = compact_graph(succ, alive)
    base = {"n_patterns": len(patterns), "trie_states": int(n), "non_accepting_states": int((~accepting).sum()),
            "live_states": int(m), "prune_passes": passes, **check}
    if m == 0:
        return {**base, "lambda_estimate": 0.0, "lambda_upper_collatz_wielandt": 0.0, "lambda_lower_cw_diag": 0.0,
                "log2_lambda": float("-inf"), "log2_lambda_upper": float("-inf"), "iterations": 0, "gap_upper_minus_estimate": 0.0}
    if m <= dense_check_max:
        A = np.zeros((m, m))
        for sb in (s0, s1):
            ok = sb < m
            np.add.at(A, (np.nonzero(ok)[0], sb[ok]), 1.0)
        base["dense_eig_max_modulus"] = float(np.max(np.abs(np.linalg.eigvals(A))))
    v = np.ones(m + 1)
    v[m] = 0.0
    est = upper = None
    new_lower = 0.0
    it = 0
    for it in range(1, max_iter + 1):
        Av = v[s0] + v[s1]
        w = Av + v[:m]
        pos = v[:m] > 0
        ratio = Av[pos] / v[:m][pos]
        new_upper = float(np.max(ratio))
        new_lower = float(np.min(ratio))
        new_est = float(w.sum() / v[:m].sum()) - 1.0
        v[:m] = w / w.max()
        if est is not None and abs(new_est - est) < tol and abs(new_upper - upper) < tol and abs(new_upper - new_est) < 1e-8:
            est, upper = new_est, new_upper
            break
        est, upper = new_est, new_upper
    return {**base, "lambda_estimate": est, "lambda_upper_collatz_wielandt": upper, "lambda_lower_cw_diag": new_lower,
            "log2_lambda": math.log2(est), "log2_lambda_upper": math.log2(upper), "iterations": it,
            "gap_upper_minus_estimate": upper - est}


# ---------------------------------------------------------------- null measurement bundle
def null_bundle(name, counts, lang, mffs, stop, extra):
    """Checks a null, derives its MFF strings and automaton, and records its description."""
    top = max(lang) if lang else 0
    for m in lang:
        assert len(lang[m]) == counts[m - 1]
    for m in sorted(lang):
        if m >= 2 and len(mffs[m]):
            prev = set(lang[m - 1].tolist())
            cur = set(lang[m].tolist())
            mask = (1 << (m - 1)) - 1
            for w in mffs[m][:50].tolist():
                assert w not in cur and (w >> 1) in prev and (w & mask) in prev
    strs = [to_str(w, m) for m in sorted(mffs) for w in mffs[m].tolist()]
    delta = accepting = None
    if strs:
        delta, accepting, _ = build_ac(strs)
        regen = enumerate_language(delta, accepting, top)
        for m in lang:
            assert np.array_equal(regen[m], lang[m]), f"{name}: its MFFs do not regenerate its length-{m} words"
    mff_counts = [int(len(mffs.get(m, []))) for m in range(1, top + 1)]
    cands = [int(counts[m - 1] + len(mffs.get(m, []))) for m in range(1, top + 1)]
    log(f"{name}: defined through length {top}" + (f" (ran out of candidates at length {stop})" if stop else " (reached length 60)"))
    log(f"{name}: candidates per length: {cands}")
    log(f"{name}: MFF count per length: {mff_counts}; total {sum(mff_counts)}")
    if strs:
        log(f"{name}: its own MFFs regenerate exactly its word sets at every defined length")
    desc = {"seed": SEED, "defined_through_length": int(top), "ran_out_at_length": stop, "candidates_per_length": cands,
            "mff_counts_per_length": mff_counts, "mff_total": int(sum(mff_counts)), **extra}
    return {"name": name, "lang": lang, "mff_strs": strs, "mff_set": set(strs), "delta": delta, "accepting": accepting,
            "top": top, "desc": desc}


# ---------------------------------------------------------------- main
def main():
    rec = json.loads(RECORD.read_text())
    counts = rec["counts"]
    forbidden = rec["forbidden"]
    words_last = rec["words_last_length"]
    assert rec["max_length"] == MAX_LEN and len(counts) == MAX_LEN
    log(f"record: {RECORD.name}, {len(forbidden)} MFFs, |R_60| = {counts[-1]}, {len(words_last)} words listed")
    out = {"record": str(RECORD.relative_to(P1)), "seed": SEED, "preregistration": "PREREGISTRATION-R-STRUCTURE.md"}

    delta, accepting, depth = build_ac(forbidden)
    log(f"AC automaton (all MFFs): {len(accepting)} trie states, {int(accepting.sum())} accepting")
    for f in forbidden:
        assert is_forbidden(f, delta, accepting)
    mff_set = set(forbidden)
    assert len(mff_set) == len(forbidden)

    # ---- enumeration gate
    lang = enumerate_language(delta, accepting, MAX_LEN)
    got = [int(len(lang[m])) for m in range(1, MAX_LEN + 1)]
    mism = [(m + 1, got[m], counts[m]) for m in range(MAX_LEN) if got[m] != counts[m]]
    assert not mism, f"enumeration disagrees with the record: {mism[:5]}"
    listed = np.sort(np.array([int(s, 2) for s in words_last], dtype=np.uint64))
    assert len(listed) == len(lang[MAX_LEN]) and np.array_equal(listed, lang[MAX_LEN]), "R_60 word set disagrees with the record"
    log("GATE enumeration: |R_m| reproduces the record at every m = 1..60 and the R_60 word set matches exactly")
    out["enumeration_gate"] = {"counts_match_all_m": True, "r60_word_set_matches": True, "counts": got}

    # ---- nulls
    pre_lang, pre_mffs, pre_stop = build_null(counts, np.random.default_rng(SEED), MAX_LEN)
    survey = Counter()
    for k in range(SURVEY_SEEDS):
        sl, _, _ = build_null(counts, np.random.default_rng(SEED + k), MAX_LEN, quiet=True)
        survey[max(sl)] += 1
    survey_txt = ", ".join(f"length {m}: {c} seeds" for m, c in sorted(survey.items()))
    log(f"null_prereg survey over seeds {SEED}..{SEED + SURVEY_SEEDS - 1}: last defined length -> {survey_txt}; max {max(survey)}")
    pre = null_bundle("null_prereg", counts, pre_lang, pre_mffs, pre_stop, {
        "construction": "pre-registered: length by length, candidates wb with w and (wb)[1:] in the length-(m-1) set, uniform subset of size |R_m| via default_rng(seed).choice(n_candidates, size, replace=False) on the sorted candidate list, stop when candidates < |R_m|",
        "survey_seeds": [SEED, SEED + SURVEY_SEEDS - 1], "survey_last_defined_length": {str(m): c for m, c in sorted(survey.items())}})
    bt_lang, bt_mffs, bt_stop, bt_stats = build_null_backtracking(counts, np.random.default_rng(SEED), MAX_LEN, BT_PER_LEVEL, BT_BUDGET)
    log(f"null_bt: {bt_stats}")
    bt = null_bundle("null_bt", counts, bt_lang, bt_mffs, bt_stop, {
        "construction": "SUPPLEMENTARY, post hoc: the same uniform draw and seed on a fresh generator; a draw at length m is retried when the length-(m+1) candidates fall below |R_(m+1)| (at most per_level tries per length), backtracking one length when a length is exhausted",
        "stats": bt_stats})
    out["null_prereg"] = pre["desc"]
    out["null_bt"] = bt["desc"]
    nulls = [pre, bt]

    # ---- S1
    s1 = {"R": {q: follower_counts(lang, q, MAX_LEN - q) for q in QS}}
    for nb in nulls:
        s1[nb["name"]] = {q: follower_counts(nb["lang"], q, MAX_LEN - q) for q in QS}
    log("S1: follower-set counts done for R and both nulls")
    lines = ["columns: p, |L_p|, N_p(R), N_p(R)/|R_p| | N_p(null_bt), N/|L_p|, words of null_bt with no length-q extension, N over extendable words | N_p(null_prereg)"]
    for q in QS:
        lines.append(f"q={q}: p |L_p| N_R ratio_R | N_bt ratio_bt empty_bt ratio_bt_ext | N_prereg")
        for p in sorted(s1["R"][q]):
            r = s1["R"][q][p]
            b = s1["null_bt"][q].get(p)
            g = s1["null_prereg"][q].get(p)
            bs = f"{b['N']:6d} {b['ratio']:.3f} {b['empty']:5d} {b['ratio_extendable']:.3f}" if b else "   n/a"
            gs = f"{g['N']}" if g else "n/a"
            lines.append(f"  {p:2d} {r['size']:6d} {r['N']:6d} {r['ratio']:.3f} | {bs} | {gs}")
    s1_text = "\n".join(lines)
    print(s1_text, flush=True)
    R16 = s1["R"][16]
    lo, hi = S1_WINDOW
    growth = R16[hi]["N"] / R16[lo]["N"]
    per_unit = growth ** (1.0 / (hi - lo))
    steps = [R16[p + 1]["N"] / R16[p]["N"] for p in range(lo, hi)]
    ratios = [R16[p]["ratio"] for p in range(lo, hi + 1)]
    null_ratios = {nb["name"]: [s1[nb["name"]][16][p]["ratio"] for p in range(lo, hi + 1) if p in s1[nb["name"]][16]] for nb in nulls}
    kill_growth = per_unit > 1.05
    kill_ratio = min(ratios) > 0.9
    stop_growing = R16[hi]["N"] <= 1.05 * R16[lo]["N"]
    verdicts = {}
    for name, nr in null_ratios.items():
        confirm = stop_growing and max(ratios) < 0.5 and bool(nr) and min(nr) > 0.9
        verdicts[name] = "KILLED" if (kill_growth or kill_ratio) else ("CONFIRMED" if confirm else "INDETERMINATE")
    s1_verdict = (
        f"S1 {verdicts['null_prereg']} (pre-registered null) / {verdicts['null_bt']} (supplementary null_bt): "
        f"N_36(16)={R16[lo]['N']}, N_44(16)={R16[hi]['N']}, N_44/N_36={growth:.4f} (hypothesis needs <=1.05: {stop_growing}), "
        f"per-unit growth={per_unit:.4f} (kill if >1.05: {kill_growth}), max single step={max(steps):.4f}; "
        f"ratio N_p(16)/|R_p| on p=36..44 min={min(ratios):.3f} max={max(ratios):.3f} (kill if min>0.9: {kill_ratio}; confirm needs max<0.5: {max(ratios) < 0.5}); "
        + "; ".join(f"{name} ratio on the same p: " + (f"min={min(nr):.3f} max={max(nr):.3f} over {len(nr)} p values" if nr else "n/a (not defined at p+16)") for name, nr in null_ratios.items())
    )
    bt16 = s1["null_bt"][16]
    if bt16:
        pm = max(bt16)
        b = bt16[pm]
        s1_verdict += (f"; largest p where null_bt is defined for q=16: p={pm}: R N={R16[pm]['N']} ratio={R16[pm]['ratio']:.3f}, "
                       f"null_bt N={b['N']} ratio={b['ratio']:.3f} (words with no length-16 extension {b['empty']} of {b['size']}; ratio over extendable words {b['ratio_extendable']:.3f})")
    log(s1_verdict)
    out["S1"] = {
        "definition": "N_p(q) = number of distinct sets {v in {0,1}^q : wv in L_(p+q)} over w in L_p; an empty follower set counts as one set; 'empty' = number of w with no length-q extension",
        "R": {str(q): {str(p): v for p, v in s1["R"][q].items()} for q in QS},
        "null_bt": {str(q): {str(p): v for p, v in s1["null_bt"][q].items()} for q in QS},
        "null_prereg": {str(q): {str(p): v for p, v in s1["null_prereg"][q].items()} for q in QS},
        "window": list(S1_WINDOW),
        "N36_16": R16[lo]["N"], "N44_16": R16[hi]["N"], "growth_44_over_36": growth, "per_unit_growth": per_unit,
        "single_step_growth_36_44": steps, "ratio_36_44": ratios, "null_ratio_36_44": null_ratios,
        "kill_growth": bool(kill_growth), "kill_ratio": bool(kill_ratio), "stop_growing_hypothesis": bool(stop_growing),
        "verdict": verdicts, "verdict_text": s1_verdict,
    }

    # ---- S2
    c = [0] * (MAX_LEN + 1)
    for f in forbidden:
        c[len(f)] += 1
    bt_counts = bt["desc"]["mff_counts_per_length"]
    lines = ["m c_m c_m/c_(m-1) | null_bt c_m"]
    for m in range(1, MAX_LEN + 1):
        ratio = f"{c[m] / c[m - 1]:.3f}" if c[m - 1] else "  -  "
        nm = bt_counts[m - 1] if m <= bt["top"] else "n/a"
        lines.append(f"  {m:2d} {c[m]:4d} {ratio} | {nm}")
    xs = np.arange(30, MAX_LEN + 1)
    fit_mff = float(np.polyfit(xs, np.log2([c[m] for m in xs]), 1)[0])
    fit_lang = float(np.polyfit(xs, np.log2([counts[m - 1] for m in xs]), 1)[0])
    lines.append(f"log2 slope fit over m=30..60: MFF counts {fit_mff:.4f} per symbol, |R_m| {fit_lang:.4f} per symbol")
    pump_R = pumping(forbidden, mff_set, delta, accepting, PUMP_LO, PUMP_HI, MAX_LEN)

    def pump_line(label, pr, lo_, hi_):
        return (f"pumping {label}, MFF lengths {lo_}..{hi_}: {pr['n_mff_in_window']} MFFs, {pr['n_square']} contain a square of a period block, "
                f"{pr['n_pumpable_any']} pumpable (some occurrence) = {pr['fraction'] if pr['fraction'] is None else round(pr['fraction'], 4)}, "
                f"{pr['n_pumpable_all_occurrences']} pumpable at every occurrence, "
                f"{pr['n_not_pumpable_but_some_pumped_word_forbidden']} not pumpable but some pumped word is forbidden (non-minimal)\n"
                "  per block (square-containing, pumpable): " + ", ".join(f"{v}: ({d['square']}, {d['pumpable']})" for v, d in pr["per_block"].items()))

    lines.append(pump_line("R", pump_R, PUMP_LO, PUMP_HI))
    pumps = {}
    pump_R_same = None
    for nb in nulls:
        hi_n = min(PUMP_HI, nb["top"] - max(len(v) for v in BLOCKS))
        if nb["delta"] is not None and hi_n >= PUMP_LO:
            pumps[nb["name"]] = pumping(nb["mff_strs"], nb["mff_set"], nb["delta"], nb["accepting"], PUMP_LO, hi_n, nb["top"])
            lines.append(pump_line(nb["name"], pumps[nb["name"]], PUMP_LO, hi_n))
            if hi_n < PUMP_HI:
                pump_R_same = pumping(forbidden, mff_set, delta, accepting, PUMP_LO, hi_n, MAX_LEN)
                lines.append(pump_line(f"R on the {nb['name']} window", pump_R_same, PUMP_LO, hi_n))
        else:
            pumps[nb["name"]] = None
            lines.append(f"pumping {nb['name']}: not available (defined through length {nb['top']}, window needs MFFs of length >= {PUMP_LO} with pumped length <= {nb['top']})")
    s2_text = "\n".join(lines)
    print(s2_text, flush=True)
    fr = pump_R["fraction"]
    s2_verdicts = {}
    for name, pn in pumps.items():
        fn = pn["fraction"] if pn else None
        if fr is None:
            s2_verdicts[name] = "INDETERMINATE"
        elif fr < 0.10:
            s2_verdicts[name] = "KILLED"
        elif fr >= 0.50 and fn is not None and fn <= 0.05:
            s2_verdicts[name] = "CONFIRMED"
        else:
            s2_verdicts[name] = "INDETERMINATE"
    fb = pumps["null_bt"]["fraction"] if pumps["null_bt"] else None
    s2_verdict = (f"S2 {s2_verdicts['null_prereg']} (pre-registered null) / {s2_verdicts['null_bt']} (supplementary null_bt): "
                  f"pumpable fraction R = {pump_R['n_pumpable_any']}/{pump_R['n_square']} = {round(fr, 4) if fr is not None else None} (kill if <0.10, confirm needs >=0.50); "
                  f"null_bt = " + (f"{pumps['null_bt']['n_pumpable_any']}/{pumps['null_bt']['n_square']} = {round(fb, 4) if fb is not None else None} (confirm needs <=0.05)" if pumps["null_bt"] else "n/a")
                  + "; null_prereg = n/a (defined through length 2)")
    log(s2_verdict)
    out["S2"] = {
        "mff_counts_per_length": c[1:],
        "growth_ratio_per_length": [(c[m] / c[m - 1]) if c[m - 1] else None for m in range(1, MAX_LEN + 1)],
        "log2_slope_fit_30_60_mff": fit_mff, "log2_slope_fit_30_60_lang": fit_lang,
        "pumping_R": pump_R, "pumping_R_on_null_bt_window": pump_R_same, "pumping_null_bt": pumps["null_bt"], "pumping_null_prereg": pumps["null_prereg"],
        "verdict": s2_verdicts, "verdict_text": s2_verdict,
    }

    # ---- S3
    s3 = {"R": {}, "null_bt": {}, "null_prereg": {}}
    lines = ["L n_patterns trie_states live_states log2_lambda(est) log2_lambda(CW upper) iterations gap | null_bt: n_patterns live log2_lambda"]
    for L in LS:
        pats = [f for f in forbidden if len(f) <= L]
        r = spectral_radius(pats, expected_counts=counts)
        s3["R"][L] = r
        log(f"S3 L={L}: R {r['n_patterns']} patterns, {r['trie_states']} trie states, {r['live_states']} live, log2 lambda = {r['log2_lambda']:.10f} (CW upper {r['log2_lambda_upper']:.10f}), {r['iterations']} iterations, gap {r['gap_upper_minus_estimate']:.2e}; "
            f"SFT counts agree with |R_n| through n={L}: {r['sft_counts_agree_through_L']}; SFT count log2 ratio at n: {dict((k, round(v, 6)) for k, v in r['sft_count_log2_ratio_at'].items())}"
            + (f"; dense eigvals max modulus {r['dense_eig_max_modulus']:.10f} (diff from estimate {r['dense_eig_max_modulus'] - r['lambda_estimate']:.1e})" if 'dense_eig_max_modulus' in r else ''))
        ntxt = "n/a"
        for nb in nulls:
            if nb["delta"] is not None and L <= nb["top"]:
                nr = spectral_radius([f for f in nb["mff_strs"] if len(f) <= L], expected_counts=counts[:nb["top"]])
                s3[nb["name"]][L] = nr
                log(f"S3 L={L}: {nb['name']} {nr['n_patterns']} patterns, {nr['live_states']} live, log2 lambda = {nr['log2_lambda']:.10f} (CW upper {nr['log2_lambda_upper']:.10f}), {nr['iterations']} iterations, gap {nr['gap_upper_minus_estimate']:.2e}")
                if nb["name"] == "null_bt":
                    ntxt = f"{nr['n_patterns']} {nr['live_states']} {nr['log2_lambda']:.6f}"
        lines.append(f"  {L:2d} {r['n_patterns']:5d} {r['trie_states']:7d} {r['live_states']:7d} {r['log2_lambda']:.6f} {r['log2_lambda_upper']:.6f} {r['iterations']:6d} {r['gap_upper_minus_estimate']:.1e} | {ntxt}")
    for nb in nulls:
        if nb["delta"] is not None and nb["top"] not in s3[nb["name"]]:
            nr = spectral_radius(nb["mff_strs"], expected_counts=counts[:nb["top"]])
            s3[nb["name"]][nb["top"]] = nr
            lines.append(f"  {nb['name']} own L={nb['top']}: {nr['n_patterns']} patterns, {nr['live_states']} live, log2 lambda = {nr['log2_lambda']:.6f} (CW upper {nr['log2_lambda_upper']:.6f}, {nr['iterations']} iterations)")
    local48 = math.log2(counts[47] / counts[46])
    local60 = math.log2(counts[59] / counts[58])
    lines.append(f"reference: local growth log2(|R_48|/|R_47|) = {local48:.4f}, log2(|R_60|/|R_59|) = {local60:.4f}")
    gate = {L: round(s3["R"][L]["log2_lambda"], 4) for L in GATE}
    gate_ok = all(abs(s3["R"][L]["log2_lambda"] - GATE[L]) < 5e-5 for L in GATE)
    seq = [s3["R"][L]["log2_lambda"] for L in LS]
    decreasing = all(seq[i + 1] < seq[i] for i in range(len(seq) - 1))
    l60 = s3["R"][60]["log2_lambda"]
    s3_gate = (f"S3 gate {'PASS' if gate_ok else 'FAIL'}: log2 lambda_2 = {s3['R'][2]['log2_lambda']:.6f} (expected 0.6942), log2 lambda_5 = {s3['R'][5]['log2_lambda']:.6f} (expected 0.6174); "
               f"sequence strictly decreasing over L: {decreasing}; log2 lambda_60 = {l60:.6f}, rigorous CW upper bound {s3['R'][60]['log2_lambda_upper']:.6f} "
               f"(expectation <= 0.35: {l60 <= 0.35}; at or below the local growth 0.15 at m=48, the pre-registered surprise threshold: {l60 <= 0.15})")
    lines.append(s3_gate)
    s3_text = "\n".join(lines)
    print(s3_text, flush=True)
    log(s3_gate)
    out["S3"] = {
        "method": "Aho-Corasick DFA of the MFFs of length <= L, accepting states and edges into them removed, dead-end states pruned; power iteration on (A+I); lambda_estimate = L1 growth ratio minus 1; lambda_upper = max_i (Av)_i/v_i, a rigorous upper bound on the spectral radius for the positive iterate v (up to floating point)",
        "R": {str(L): v for L, v in s3["R"].items()}, "null_bt": {str(L): v for L, v in s3["null_bt"].items()},
        "null_prereg": {str(L): v for L, v in s3["null_prereg"].items()},
        "gate_expected": GATE, "gate_observed": gate, "gate_pass": bool(gate_ok), "decreasing": bool(decreasing),
        "local_growth_log2_48": local48, "local_growth_log2_60": local60, "gate_text": s3_gate,
    }

    out["tables"] = {"S1": s1_text, "S2": s2_text, "S3": s3_text}
    out["runtime_s"] = time.time() - T0
    OUT.write_text(json.dumps(out, indent=1))
    log(f"record written: {OUT}")


if __name__ == "__main__":
    main()
