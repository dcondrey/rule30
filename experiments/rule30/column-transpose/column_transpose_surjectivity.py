#!/usr/bin/env python3
"""Is the space-direction column automaton of Rule 30 a Kari-Taati transpose candidate?

Kari and Taati (arXiv:1311.2319v3) state their spacetime-transpose machinery,
including the Theorem 52 bijection of locally conserved observables, for
*surjective* cellular automata.  `RESULTS-second-order-reversible-lift.md`
section 6 names this repository's space-direction column automaton

    G(u, v)[t] = v[t+1] XOR (v[t] OR u[t]),      col_(m+1) = G(col_(m-1), col_m)

as the untested candidate for Rule 30's transpose, read as the one-sided CA
``G'(u, v) = (v, G(u, v))`` on the pair alphabet.  This decides the surjectivity
hypothesis for that candidate, exactly and finitely.

Orientation, because it is easy to re-derive G in the wrong direction.  Rule 30
is ``s(t+1,x) = s(t,x-1) XOR (s(t,x) OR s(t,x+1))``, left-permutive, so only the
LEFT argument can be solved for:

    s(t,x-1) = s(t+1,x) XOR (s(t,x) OR s(t,x+1)).

The sources index columns by ``m = -x``, increasing leftward, which turns
``x-1, x, x+1`` into ``m+1, m, m-1`` and gives exactly the published form.  In
the ``+x`` convention the same identity reads ``col_(x-1) = G(col_(x+1), col_x)``.
"""

from __future__ import annotations

import argparse
import itertools
import random


def rule30_spacetime(seed: dict[int, int], times: int, xlo: int, xhi: int) -> dict[tuple[int, int], int]:
    """Rows 0..times of Rule 30 from a finite seed, over a window wide enough to be exact."""
    pad = times + 2
    lo, hi = xlo - pad, xhi + pad
    row = {x: seed.get(x, 0) for x in range(lo, hi + 1)}
    cells = {(0, x): row[x] for x in row}
    for t in range(times):
        nxt = {}
        for x in range(lo + 1, hi):
            nxt[x] = row[x - 1] ^ (row[x] | row[x + 1])
        nxt[lo] = nxt[hi] = 0
        row = nxt
        for x in row:
            cells[(t + 1, x)] = row[x]
        lo, hi = lo + 1, hi - 1
    return cells


def column_identity_control(times: int, trials: int, seed: int) -> tuple[int, int]:
    """G must reproduce the true left neighbour column of a real Rule 30 diagram."""
    rng = random.Random(seed)
    checked = failed = 0
    seeds = [{0: 1}] + [
        {x: rng.randint(0, 1) for x in range(-6, 7)} for _ in range(trials - 1)
    ]
    for support in seeds:
        cells = rule30_spacetime(support, times, -8, 8)
        for x in range(-4, 5):
            for t in range(times - 1):
                got = cells[(t + 1, x)] ^ (cells[(t, x)] | cells[(t, x + 1)])
                checked += 1
                failed += got != cells[(t, x - 1)]
    return checked, failed


def image_predicate(v: tuple[int, ...], w: tuple[int, ...]) -> bool:
    """The claimed exact image of G' at visible height h: v[t]=1 => w[t] != v[t+1]."""
    return all(w[t] != v[t + 1] for t in range(len(v) - 1) if v[t] == 1)


def image_by_enumeration(height: int) -> set[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Brute-force image of G' truncated to visible height, over all sources."""
    words = list(itertools.product((0, 1), repeat=height))
    longer = list(itertools.product((0, 1), repeat=height + 1))
    image = set()
    for v in longer:
        for u in words:
            w = tuple(v[t + 1] ^ (v[t] | u[t]) for t in range(height))
            image.add((v[:height], w))
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-height", type=int, default=9)
    parser.add_argument("--control-times", type=int, default=24)
    parser.add_argument("--control-trials", type=int, default=40)
    parser.add_argument("--seed", type=int, default=30)
    args = parser.parse_args()

    checked, failed = column_identity_control(
        args.control_times, args.control_trials, args.seed
    )
    print(f"control: G reproduces col_(x-1) on real Rule 30 diagrams -- "
          f"{checked} cells, {failed} mismatches "
          f"{'PASS' if failed == 0 else 'FAIL'}", flush=True)
    if failed:
        raise SystemExit(1)

    print("\nexact image of G'(u,v) = (v, G(u,v)) at visible height h:", flush=True)
    print("  h   |image|   4^h   closed form 4*3^(h-1)   predicate agrees   density",
          flush=True)
    mismatches = 0
    for height in range(1, args.max_height + 1):
        image = image_by_enumeration(height)
        closed = 4 * 3 ** (height - 1)
        predicted = {
            (v, w)
            for v in itertools.product((0, 1), repeat=height)
            for w in itertools.product((0, 1), repeat=height)
            if image_predicate(v, w)
        }
        agrees = predicted == image
        mismatches += not agrees
        full = 4 ** height
        print(f"  {height:2d}  {len(image):8d}  {full:8d}  {closed:8d}"
              f"              {'yes' if agrees else 'NO':3s}"
              f"          {len(image) / full:.4f}", flush=True)
        if len(image) != closed:
            mismatches += 1

    print(f"\npredicate/closed-form mismatches: {mismatches}", flush=True)
    if mismatches:
        raise SystemExit(1)

    print("\nVERDICT: G' is NOT surjective.  Its image is the SFT "
          "{(v,w) : v[t]=1 => w[t] != v[t+1]},", flush=True)
    print("of size 4*3^(h-1) against 4^h, entropy log 3 < log 4, density (3/4)^(h-1) -> 0.",
          flush=True)
    print("Kari-Taati's transpose machinery is stated for surjective CA, so the literal",
          flush=True)
    print("two-column candidate does not meet its hypothesis.", flush=True)


if __name__ == "__main__":
    main()
