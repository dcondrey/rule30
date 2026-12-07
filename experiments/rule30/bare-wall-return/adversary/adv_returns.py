"""Adversary toolkit for the bare-wall first-return relation (0111-driven Rule 30 right half-line).

Row y: bit j-1 = x_j at a zero-phase time, zero tail. G = four updates with drive (0,1,1,1).
H = {y : y mod 32 in {8,16,24}}; a block k with G^k(y) in H precedes a bad sample x_1(4(k+1)) = 1.
first_return(h): the next k >= 1 with G^k(h) in H. "No return" is reported only when the orbit enters
a closed zero-safe set (lift(S20) or C_m, m = number of leading P blocks), which forces x_1 = 0 at
every later zero phase and hence no later H state (h in H would give an odd G(h)). Otherwise the
result is "no return observed within cutoff".

Written independently of ../proof and ../../entry-descent/adv_*.py; only safe_L20.npy and C(m) of
../../safe-invariant/pumped_check.py are reused.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SAFE = HERE.parents[1] / "safe-invariant"
sys.path.insert(0, str(SAFE))
from pumped_check import C as _C_family  # noqa: E402

D = (0, 1, 1, 1)
M20 = (1 << 20) - 1
PNUM = 50  # P = 0100110, leftmost cell = bit 0
S20 = bytes(np.load(SAFE / "safe_L20.npy").astype(np.uint8))
_CM = {}

# Rule 30 truth table, (left, centre, right) -> new centre.
R30 = {(0, 0, 0): 0, (0, 0, 1): 1, (0, 1, 0): 1, (0, 1, 1): 1, (1, 0, 0): 1, (1, 0, 1): 0, (1, 1, 0): 0, (1, 1, 1): 0}
R90 = {(a, b, c): a ^ c for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def cells_step(xs, c, table=R30):
    """xs = [x_1..x_n] with zero tail implied; returns the full next row [x_1..x_(n+1)]."""
    ext = [c] + list(xs) + [0, 0]
    return [table[(ext[j - 1], ext[j], ext[j + 1])] for j in range(1, len(xs) + 2)]


def to_cells(y):
    return [(y >> i) & 1 for i in range(y.bit_length())]


def from_cells(xs):
    return sum(b << i for i, b in enumerate(xs))


def G(y):
    for c in D:
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def G90(y):
    for c in D:
        y = ((y << 1) | c) ^ (y >> 1)
    return y


def inH(y):
    return y % 32 in (8, 16, 24)


def cm(m):
    s = _CM.get(m)
    if s is None:
        s = _CM[m] = frozenset(_C_family(m))
    return s


def certified(y):
    """'S20' or 'C<m>' if y's prefix is in a closed zero-safe set, else None."""
    if S20[y & M20]:
        return "S20"
    m = 0
    while (y >> (7 * m)) & 127 == PNUM:
        m += 1
    if (y & ((1 << (13 + 7 * m)) - 1)) in cm(m):
        return "C%d" % m
    return None


def first_return(h, cutoff=4000, step=G, inset=inH, cert=certified):
    """(h', gap) | ('no return', k_cert, why) | ('no return observed within cutoff', cutoff)."""
    y = h
    for k in range(1, cutoff + 1):
        y = step(y)
        if inset(y):
            return y, k
        if cert is not None:
            why = cert(y)
            if why:
                return "no return", k, why
    return "no return observed within cutoff", cutoff


def chain(seed, cutoff=4000, step=G, inset=inH, cert=certified):
    """H visits along the orbit of seed: list of (k, h); status 'certified@k:why' or 'cutoff'."""
    vis, y = [], seed
    for k in range(cutoff + 1):
        if cert is not None:
            why = cert(y)
            if why:
                return vis, "certified@%d:%s" % (k, why)
        if inset(y):
            vis.append((k, y))
        y = step(y)
    return vis, "cutoff"


def col1_words(h, gap):
    """Column-1 words (x_1 at the four times of each block) for blocks 0..gap-1 starting at h."""
    out, y = [], h
    for _ in range(gap):
        w = ""
        for c in D:
            w += str(y & 1)
            y = ((y << 1) | c) ^ (y | (y >> 1))
        out.append(w)
    return out


def decompose(h):
    """2-adic reading h = 2^ell * u, u odd (ell in {3,4} on H). Assumed; no source defines ell, u."""
    ell = (h & -h).bit_length() - 1
    return ell, h >> ell


def load(module_path, name):
    spec = importlib.util.spec_from_file_location("cand_%s" % name, module_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, name)


def _key(v, order):
    """Map a rank value into a Python-comparable key in a declared well-founded order."""
    if order == "int":
        assert isinstance(v, int) and v >= 0, v
        return v
    if order == "lex":  # fixed-length tuples of naturals
        assert isinstance(v, tuple) and all(isinstance(a, int) and a >= 0 for a in v), v
        return v
    if order == "shortlex":  # finite words / tuples compared by length, then lexicographically
        v = tuple(v)
        assert all(isinstance(a, int) and a >= 0 for a in v), v
        return (len(v), v)
    raise ValueError("undeclared order %r: lex on variable-length words is not well founded" % order)


def h_states(W):
    """H states of width <= W in (width, value) order."""
    for w in range(4, W + 1):
        lo = 1 << (w - 1)
        for h in range(lo, 1 << w):
            if inH(h):
                yield h


def test_rank(rank, W, order="int", cutoff=4000, chains=True, rank_name="rank"):
    """Check rank(h') < rank(h) on every first return.

    Pass 1 (minimal counterexample): every h in H of width <= W, in (width, value) order, is itself a
    seed, so the first failing h is the minimal counterexample in that order.
    Pass 2 (chains, optional): all chains from every seed of width <= W, which reach H states of
    larger width. A pass is a finite census, never a proof."""
    if isinstance(rank, tuple):
        rank = load(*rank)
    checked = 0
    for h in h_states(W):
        r = first_return(h, cutoff)
        if not isinstance(r[0], int):
            if r[0] != "no return":
                return dict(verdict="not resolved", reason="uncertified orbit", h=h, result=list(r))
            continue
        h2, gap = r
        a, b = rank(h), rank(h2)
        checked += 1
        if not _key(b, order) < _key(a, order):
            seg, y = [h], h
            for _ in range(gap):
                y = G(y)
                seg.append(y)
            return dict(verdict="refuted with witness", rank=rank_name, order=order, seed=h,
                        seed_width=h.bit_length(), block_of_h=0, h=h, h_next=h2, gap=gap,
                        width_h=h.bit_length(), width_h_next=h2.bit_length(),
                        segment=seg, segment_in_H=[inH(z) for z in seg],
                        phases=col1_words(h, gap + 1), rank_h=a, rank_h_next=b, returns_checked=checked)
    out = dict(verdict="survived census (not a proof)", rank=rank_name, order=order, W=W,
               direct_returns_checked=checked)
    if chains:
        n = 0
        for s in range(1 << W):
            vis, st = chain(s, cutoff)
            if not st.startswith("certified"):
                return dict(verdict="not resolved", reason="uncertified seed", seed=s)
            for (k1, h1), (k2, h2) in zip(vis, vis[1:]):
                n += 1
                a, b = rank(h1), rank(h2)
                if not _key(b, order) < _key(a, order):
                    seg, y = [h1], h1
                    for _ in range(k2 - k1):
                        y = G(y)
                        seg.append(y)
                    return dict(verdict="refuted with witness", rank=rank_name, order=order, seed=s,
                                seed_width=s.bit_length(), block_of_h=k1, h=h1, h_next=h2, gap=k2 - k1,
                                segment=seg, segment_in_H=[inH(z) for z in seg],
                                phases=col1_words(h1, k2 - k1 + 1), rank_h=a, rank_h_next=b)
        out["chain_returns_checked"] = n
    return out


if __name__ == "__main__":
    # usage: adv_returns.py MODULE_PATH NAME W [order]
    mp, nm, W = sys.argv[1], sys.argv[2], int(sys.argv[3])
    order = sys.argv[4] if len(sys.argv) > 4 else "int"
    import json
    print(json.dumps(test_rank((mp, nm), W, order, rank_name=nm), default=str))
