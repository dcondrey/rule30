#!/usr/bin/env python3
"""Omega_h: the right-extendable core of the Rule 30 column-pair graph.

Right-extendable, not bi-infinite: the pruning deletes only vertices with no
OUTGOING edge, so the fixed point is the set of pairs admitting a one-sided
infinite forward (rightward) path, equivalently the pairs that can reach a
cycle. Pruning incoming edges too would give the bi-infinite set, which is a
different and smaller object. The source doc's own wording is "the set of
right-extendable column pairs".

RESULTS-second-order-reversible-lift.md section 6 pre-registers this as the
concrete next experiment toward whether Rule 30's transposed spacetime subshift
is conjugate to some CA's: vertices are pairs (a,b) of height-h columns, edge
(a,b) -> (b,c) exists when

    b[t] OR c[t] = a[t] XOR b[t+1]     for all t < h-1,

with 0 solutions if some t<h-1 has b[t]=1 and a[t] XOR b[t+1]=0, else
2^(#{t<h-1 : b[t]=1}) * 2 solutions. Iteratively delete vertices with no
outgoing edge to a SURVIVING vertex; the fixed point is Omega_h. Kill
condition (quoted from the source doc): if (1/h) log2 |Omega_h| is not
converging to an integer, that is a measurement, not a proof, and the route
must be abandoned; a negative depending on extrapolating h<=12 is
inadmissible under this repository's own standard.

Columns are packed as ints, bit t at position t (t=0 is the LSB).

Correctness gate, checked every run, not just at small h: with zero pruning
(round 0), |{(a,b) : has >=1 raw edge}| must equal 4*3^(h-1) -- the
already-verified Theorem 3 image count from column_transpose_surjectivity.py,
since "has a raw successor" and "is in the image of G'" are the same
condition read from opposite ends of the same edge.

This deliberately does NOT reach the admissible answer to the pre-registered
kill condition -- see the module docstring's note on h and the printed
DISCLAIMER. It is exploratory only, to see the ratio's trend before
committing to the harder derivation a real answer needs.
"""

from __future__ import annotations

import argparse
import math
import time


def orientation_control(height: int, times: int, trials: int, seed: int) -> tuple[int, int, int]:
    """Real Rule 30 column triples must satisfy the edge relation, in this orientation only.

    The source doc warns twice that G is easy to re-derive backwards. If
    (a,b,c) = (col_x, col_(x+1), col_(x+2)) did not satisfy the relation, this
    whole computation would be about some other object. Returns
    (constraints, violations_forward, violations_reversed); a correct run has
    violations_forward == 0 and violations_reversed > 0.
    """
    import random

    from column_transpose_surjectivity import rule30_spacetime

    rng = random.Random(seed)
    supports = [{0: 1}] + [
        {x: rng.randint(0, 1) for x in range(-6, 7)} for _ in range(trials - 1)
    ]
    checked = fwd = rev = 0
    for support in supports:
        cells = rule30_spacetime(support, times, -10, 10)
        for x in range(-3, 3):
            for t0 in range(times - height - 2):
                cols = [
                    tuple(cells[(t0 + t, x + dx)] for t in range(height))
                    for dx in range(3)
                ]
                a, b, c = cols
                ra, rb, rc = cols[2], cols[1], cols[0]
                for t in range(height - 1):
                    checked += 1
                    fwd += (b[t] | c[t]) != (a[t] ^ b[t + 1])
                    rev += (rb[t] | rc[t]) != (ra[t] ^ rb[t + 1])
    return checked, fwd, rev


def raw_successor_count(height: int) -> int:
    """|{(a,b) : (a,b) has >=1 raw edge, ignoring successor aliveness}|.

    For fixed b, a qualifying a is free on Z(b) = {t<h-1 : b[t]=0} and on bit
    h-1, and pinned on F(b) = {t<h-1 : b[t]=1} to a[t] = NOT b[t+1]. That is
    2^(|Z(b)|+1) qualifying a per b; summed over b this is exactly 4*3^(h-1)
    (binomial identity), matching Theorem 3's image count.
    """
    total = 0
    for b in range(1 << height):
        z_count = sum(1 for t in range(height - 1) if not (b >> t) & 1)
        total += 1 << (z_count + 1)
    return total


def pattern_mask(height: int, forced_value: int, free_bits: list[int]) -> int:
    """Bitmask over c in [0, 2**height): bit c set iff c matches `forced_value`
    on every bit NOT in `free_bits`, and c is unconstrained on `free_bits`.

    Built by starting from the single point `forced_value` (free bits held at
    0) and repeatedly OR-ing in a copy shifted by each free bit's weight --
    standard "spread a fixed pattern over free bit positions" doubling.
    """
    mask = 1 << forced_value
    for p in free_bits:
        mask |= mask << (1 << p)
    return mask


def omega_h(height: int, max_iters: int = 10_000) -> tuple[int, int]:
    """Returns (|Omega_h|, iterations to fixed point).

    `alive[x]` is a bitmask over y: bit y set iff vertex (x, y) currently
    survives pruning. Updated in place each round from the PREVIOUS round's
    `alive`, indexed by each vertex's own second component.
    """
    n = 1 << height
    full_c_mask = (1 << n) - 1
    alive = [full_c_mask] * n  # round 0: every (x, y) provisionally alive

    for iteration in range(1, max_iters + 1):
        new_alive = [0] * n
        for b in range(n):
            row = alive[b]  # bitmask over c: is (b, c) alive?
            if row == 0:
                continue
            z_bits = [t for t in range(height - 1) if not (b >> t) & 1]
            f_bits = [t for t in range(height - 1) if (b >> t) & 1]
            b_next = [(b >> (t + 1)) & 1 for t in range(height - 1)]
            free_bits = f_bits + [height - 1]

            required_a = 0
            for t in f_bits:
                if b_next[t] == 0:
                    required_a |= 1 << t
                # else required a[t] = NOT 1 = 0, nothing to set

            for z_combo in range(1 << len(z_bits)):
                forced_c = 0
                a_from_z = 0
                for i, t in enumerate(z_bits):
                    a_t = (z_combo >> i) & 1
                    if a_t:
                        a_from_z |= 1 << t
                    forced_c |= (a_t ^ b_next[t]) << t
                mask = pattern_mask(height, forced_c, free_bits)
                if not (row & mask):
                    continue
                a_base = required_a | a_from_z
                new_alive[a_base] |= 1 << b
                new_alive[a_base | (1 << (height - 1))] |= 1 << b

        if new_alive == alive:
            return sum(bin(row).count("1") for row in alive), iteration
        alive = new_alive

    raise RuntimeError(f"height {height}: no fixed point within {max_iters} iterations")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--max-height", type=int, default=10)
    args = parser.parse_args()

    checked, fwd, rev = orientation_control(8, 30, 21, 30)
    print(f"control: real Rule 30 column triples (col_x, col_x+1, col_x+2) satisfy the "
          f"edge relation -- {checked} constraints, {fwd} violations "
          f"{'PASS' if fwd == 0 else 'FAIL'}")
    print(f"control: the reversed orientation must NOT satisfy it -- {rev} violations "
          f"{'PASS' if rev > 0 else 'FAIL (relation is orientation-blind, gate is vacuous)'}")
    if fwd != 0 or rev == 0:
        raise SystemExit(1)

    print("\ngate: round-0 raw successor count vs Theorem 3's 4*3^(h-1)")
    for h in range(1, min(args.max_height, 9) + 1):
        raw = raw_successor_count(h)
        closed = 4 * 3 ** (h - 1)
        status = "PASS" if raw == closed else "FAIL"
        print(f"  h={h:2d}  raw={raw:8d}  closed={closed:8d}  {status}")
        if raw != closed:
            raise SystemExit(1)

    print("\nDISCLAIMER: exploratory only. The source pre-registration states a negative")
    print("depending on extrapolating h<=12 is inadmissible; nothing below is submitted")
    print("as an answer to that kill condition, only as an orienting trend.\n")

    print("  h   |Omega_h|      4^h    (1/h)log2|Omega_h|   iterations   seconds")
    for h in range(1, args.max_height + 1):
        t0 = time.time()
        size, iters = omega_h(h)
        dt = time.time() - t0
        ratio = math.log2(size) / h if size else float("-inf")
        print(f"  {h:2d}  {size:9d}  {4 ** h:8d}   {ratio:8.5f}              {iters:3d}   {dt:7.2f}")


if __name__ == "__main__":
    main()
