"""Candidate ranks on the H-return relation, the exact return-pair extractor and a tester.

H = {y : y mod 32 in {8, 16, 24}}; G(y) is odd iff y in H (trigger). A return pair is (h, h', g):
h and h' = G^g(h) consecutive H-visits on one exact orbit (g >= 2), before certified entry.
A rank r passes a pair if r(h') < r(h) (strict descent along returns, which is what a
well-founded descent needs); 'weak' candidates are documented as non-increasing on every block.

Usage:  candidates.py theoremR W  per-seed check of the Theorem R bounds on widths <= W
        candidates.py NAME [W]   test candidate NAME on every seed of width <= W (default 14)
        candidates.py rule90 [K] Rule 90 zero seed: its return set and each candidate along it
Order of the first violation: seed width, seed value, block (as ../../entry-descent/adv_test_rank.py).
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from lib import G, certified, inH

HERE = Path(__file__).resolve().parent
SI = HERE.parents[1] / "safe-invariant"


def return_pairs(y0, cap=4000):
    """Exact consecutive H-visit pairs (k, h, k', h') on the orbit of y0 before certified entry."""
    vis, y = [], y0
    for k in range(cap):
        if certified(y):
            break
        if inH(y):
            vis.append((k, y))
        y = G(y)
    else:
        raise RuntimeError("seed %d not certified within %d blocks" % (y0, cap))
    return [(a[0], a[1], b[0], b[1]) for a, b in zip(vis, vis[1:])]


@lru_cache(None)
def _height():
    return np.load(HERE / "K20_height.npy")


@lru_cache(None)
def _core(L):
    return frozenset(int(x) for x in np.load(HERE / ("core_L%d.npy" % L)))


# ---------------------------------------------------------------- candidates
def rank_height20(h):
    """Condensation height of the 20-prefix of h in K_20 = (window-20 graph off S20, all 16
    exteriors); 0 on S20. PROVED non-increasing along every block for every row (finite check of
    all 2^20 x 16 transitions, scc_height.py), strictly decreasing unless both prefixes lie in the
    same nontrivial SCC (A: 14179 states, height 16; B: 44 states, height 23)."""
    return int(_height()[h & ((1 << 20) - 1)])


def rank_core_depth(h):
    """Lexicographic refinement packed as an integer: 4 - (number of windows L in 20,24,28,32 with
    the L-prefix of h in Core_L). Core_L as in refine.py. Not monotone per block in general (the
    core statement is eventual); proposed as an H-return rank."""
    d = 0
    if (h & ((1 << 20) - 1)) in _core20():
        d += 1
        for L in (24, 28, 32):
            if (h & ((1 << L) - 1)) in _core(L):
                d += 1
            else:
                break
    return 4 - d


@lru_cache(None)
def _core20():
    lab = np.load(HERE / "K20_scc_labels.npy")
    info = json.loads((HERE / "K20_height.json").read_text())
    S = np.load(SI / "safe_L20.npy").astype(bool)
    keep = ((lab == info["label_A"]) | (lab == info["label_B"])) & ~S
    return frozenset(int(x) for x in np.flatnonzero(keep))


def rank_quiet_prefix(h):
    """Length of the zero run starting at cell 1 of G(h)'s inner row u = G(h) >> 1 (the inner
    row the wall has just read through the masked phases). Proposed: the quiet window the bad
    event consumes shrinks along returns."""
    u = G(h) >> 1
    return (u & -u).bit_length() - 1 if u else 10 ** 6


def rank_lex_height_inner(h):
    """(height20(h), height20(h >> 4)) packed lexicographically: the wall prefix first, then the
    same height evaluated on the row seen from cell 5 (the cells the trigger does not read)."""
    return rank_height20(h) * 64 + rank_height20(h >> 4)


CANDIDATES = {k: v for k, v in globals().items() if k.startswith("rank_")}


def test(name, W, cap=4000):
    r = CANDIDATES[name]
    pairs = 0
    for y0 in range(1 << W):
        for k, h, k2, h2 in return_pairs(y0, cap):
            pairs += 1
            a, b = r(h), r(h2)
            if not b < a:
                return dict(candidate=name, ok=False, seed=y0, seed_width=y0.bit_length(), k=k, k2=k2,
                            h=h, h2=h2, rank_h=a, rank_h2=b, pairs_checked=pairs)
    return dict(candidate=name, ok=True, W=W, pairs_checked=pairs)


# ---------------------------------------------------------------- Rule 90 control
def G90(y):
    for c in (0, 1, 1, 1):
        y = ((y << 1) | c) ^ (y >> 1)
    return y


def rule90(K=64):
    """Zero seed under Rule 90: trigger is G90(y) odd iff x_3 XOR x_5 = 1 (H90). Returns the first
    return pairs and each candidate's values along them (candidates evaluated on the Rule 90 rows,
    which is where a sound proof's descent step must break)."""
    y, vis = 0, []
    for k in range(K):
        if ((y >> 2) ^ (y >> 4)) & 1:
            vis.append((k, y))
        assert (G90(y) & 1) == (((y >> 2) ^ (y >> 4)) & 1)
        y = G90(y)
    pairs = [(a[0], a[1], b[0], b[1]) for a, b in zip(vis, vis[1:])]
    out = {}
    for name, r in CANDIDATES.items():
        first = None
        for k, h, k2, h2 in pairs:
            if not r(h2) < r(h):
                first = dict(k=k, k2=k2, rank_h=r(h), rank_h2=r(h2))
                break
        out[name] = first
    return dict(H90_visits=[k for k, _ in vis][:20], first_nondecrease=out)


# ---------------------------------------------------------------- Theorem R per-seed check
@lru_cache(None)
def _labAB():
    info = json.loads((HERE / "K20_height.json").read_text())
    return np.load(HERE / "K20_scc_labels.npy"), info["label_A"], info["label_B"]


def theorem_R_counts(y, cap=4000):
    """Plain simulation of one row until certified entry. Returns
    bad_outside_A: blocks k with x_1(4k) = 1 and 20-prefix of G^k(y) not in A (S20 never bad);
    B_stay: number of blocks with 20-prefix in B; B_bad: bad blocks among them;
    H_outside_A: H-visits h with G(h) outside A; A_entries: number of separate A stays.
    Theorem R claims bad_outside_A <= 19, B_stay <= 26, B_bad <= 9, A_entries <= 1."""
    lab, A, B = _labAB()
    S = _S20()
    M = (1 << 20) - 1
    bo = bs = bb = ho = ent = 0
    prevA = False
    for k in range(cap):
        p = y & M
        inA = (not S[p]) and lab[p] == A
        inB = (not S[p]) and lab[p] == B
        if inA and not prevA:
            ent += 1
        prevA = inA
        if y & 1 and not inA:
            bo += 1
        if inB:
            bs += 1; bb += y & 1
        if inH(y) and not ((not S[G(y) & M]) and lab[G(y) & M] == A):
            ho += 1
        if certified(y):   # no bad sample, H-visit or B block after any certified entry
            break
        y = G(y)
    else:
        raise RuntimeError("cap")
    return dict(bad_outside_A=bo, B_stay=bs, B_bad=bb, H_outside_A=ho, A_entries=ent)


@lru_cache(None)
def _S20():
    return np.load(SI / "safe_L20.npy").astype(bool)


def check_theorem_R(W):
    mx = dict(bad_outside_A=(0, None), B_stay=(0, None), B_bad=(0, None), H_outside_A=(0, None),
              A_entries=(0, None))
    for y0 in range(1 << W):
        r = theorem_R_counts(y0)
        for kk, v in r.items():
            if v > mx[kk][0]:
                mx[kk] = (v, y0)
    ok = mx["bad_outside_A"][0] <= 19 and mx["B_stay"][0] <= 26 and mx["B_bad"][0] <= 9 and mx["A_entries"][0] <= 1
    return dict(W=W, ok=ok, maxima={k: dict(value=v, seed=s) for k, (v, s) in mx.items()})


if __name__ == "__main__":
    if sys.argv[1] == "theoremR":
        print(json.dumps(check_theorem_R(int(sys.argv[2]))))
    elif sys.argv[1] == "rule90":
        print(json.dumps(rule90(int(sys.argv[2]) if len(sys.argv) > 2 else 64)))
    else:
        print(json.dumps(test(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 14)))
