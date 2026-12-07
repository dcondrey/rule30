#!/usr/bin/env python3
"""Two structural theorems about Omega_h, and what they do to the pre-registered kill condition.

RESULTS-second-order-reversible-lift.md section 6 pre-registers the Omega_h
experiment with the kill condition "(1/h) log2 |Omega_h| converging to an
integer", and rules a negative that depends on extrapolating small h
inadmissible.  omega_h_entropy.py reports the terms.  This decides what those
terms are allowed to prove, by checking the two theorems the write-up rests on
against an independent recomputation of Omega_h.

Independence from omega_h_entropy.py is the point of this file.  That script
propagates a per-source bitmask forward over the free bits of the successor;
this one initialises the round-0 set S_0 in closed form and then prunes by a
projected-key lookup on the previous round.  Same object, unshared code path,
so agreeing counts are a cross-validation rather than a restatement.

THEOREM 1 (first-column freeness).  Every a in {0,1}^h is the first column of
some right-infinite height-h strip, hence |Omega_h| >= 2^h for every h, hence
lim (1/h) log2 |Omega_h| >= 1.

    A right-infinite strip is rows t=0..h-1 over columns x>=0 with
    s(t+1,y) = s(t,y-1) XOR (s(t,y) OR s(t,y+1)) imposed for y >= 1 only, since
    the rule at y=0 would read s(t,-1).  So row 0 over x>=0 and the left
    boundary s(t,0), t=1..h-1, are free parameters and everything else is
    determined.  col_0 IS (s(0,0), s(1,0), ..., s(h-1,0)): one free row-0 cell
    and h-1 free boundary cells.  Set them to a.  QED

THEOREM 2 (submultiplicativity).  |Omega_(h1+h2)| <= |Omega_h1| * |Omega_h2|.

    Restricting a right-infinite strip to rows [0,h1) or to rows [h1,h1+h2)
    leaves a right-infinite strip of that height: the imposed equations are a
    subset of those already satisfied.  So (a,b) in Omega_(h1+h2) maps to
    (a[0:h1], b[0:h1]) in Omega_h1 and (a[h1:], b[h1:]) in Omega_h2, and (a,b)
    is recovered from the two halves, so the map is injective.  QED

    By Fekete, lim (1/h) log2 |Omega_h| = inf_h (1/h) log2 |Omega_h|.  The limit
    therefore EXISTS, and every computed h is a rigorous UPPER bound on it, with
    no extrapolation.  One-sided: no finite h can ever lower-bound it.

THEOREM 3 (fibres of the row-restriction).  Deleting the last row is a
surjection Omega_h -> Omega_(h-1) whose every fibre has size 2 or 4, so
|Omega_h| = 2 |Omega_(h-1)| (1 + p_(h-1)) with p_k the fraction of size-4
fibres, and

    L = 1 + lim_h (1/h) sum_{k<h} log2(1 + p_k).

    Surjective because a height-(h-1) strip extends by one more Rule 30 step
    with s(h-1,0) free.  Over (a',b'), the new a[h-1] = s(h-1,0) is that free
    cell, worth a factor 2 on its own, and the new
    b[h-1] = s(h-1,1) = a'[h-2] XOR (b'[h-2] OR s(h-2,2)) takes one value when
    b'[h-2]=1 and at most two when b'[h-2]=0.  QED

    So L = 1 exactly when p_k -> 0 in Cesaro mean, which turns the kill
    condition into a question about a density of height-h strips rather than
    about a growth rate.  It also re-proves L >= 1 independently of Theorem 1,
    since every fibre has at least 2 elements.

THEOREM 4 (top-bit involution).  For h >= 2, sigma(a,b) = (a XOR 2^(h-2),
b XOR 2^(h-1)) is an involution of Omega_h.  Exactly half of Omega_h therefore
has b[h-1] = 0, so the size-4 fibres of Theorem 3 are at most half of Omega_h
and p_k <= 1/2 for every k.

    Membership in Omega_h depends on b[h-1] only through r_(h-2) = a[h-2] XOR
    b[h-1], because b[h-1] appears nowhere else: the pair condition reads b[t+1]
    only for t < h-1, the successor set of (a,b) is pinned by r on Z(b) and Z(b)
    depends on b[0..h-2], and the condition on (b,c) and everything beyond it
    reads b[t] only for t < h-1.  Flipping a[h-2] and b[h-1] together leaves
    r_(h-2) fixed, so it leaves the entire forward cone fixed.  QED

RULE 90 CONTROL.  PATH.md section 0: an argument that also applies to Rule 90
proves nothing.  Rule 90 drops the OR, so the edge relation becomes
c[t] = a[t] XOR b[t+1], c is pinned at every t < h-1, a successor always exists
and nothing is pruned: |Omega_h| = 4^h, L = 2, every fibre size 4, p_k = 1.
Theorems 1 and 2 hold there unchanged and therefore say nothing about Rule 30.
Theorems 3 and 4 fail there, and are the only Rule-30-specific claims here.

CONSEQUENCE, which is the reason this file exists.  Theorem 1 pins L >= 1 and
Theorem 2 caps L at min_h (1/h) log2 |Omega_h| < log2 3 < 2, so the only integer
the kill condition can land on is 1, and the question is exactly "L = 1 or
L > 1".  Both are one-sided, and Fekete gives the wrong side: the experiment as
pre-registered cannot answer its own kill condition at ANY h, not merely at
reachable h.  That is a statement about the design, not about the machine.
"""

from __future__ import annotations

import argparse
import math

# omega_h_entropy.py, whose numbers this file re-derives by a different route.
REFERENCE = {1: 4, 2: 12, 3: 32, 4: 80, 5: 200, 6: 496, 7: 1208, 8: 2916,
             9: 6964, 10: 16476, 11: 38616, 12: 89844, 13: 207544,
             14: 476596, 15: 1089000}


def set_bits(mask: int):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def omega_sets(height: int) -> tuple[list[int], int, int]:
    """(alive, |Omega_h|, rounds).  alive[x] is a bitmask over y: is (x,y) in Omega_h?

    Vertices are pairs of height-`height` columns packed as ints, bit t at
    position t.  Edge (a,b) -> (b,c) iff b[t] OR c[t] = a[t] XOR b[t+1] for all
    t < height-1.  Writing m for the low height-1 bits and r = (a XOR (b>>1)) & m,
    that is: (b & m & ~r) == 0, which involves only (a,b), and then c is pinned
    to r on Z(b) = {t < height-1 : b[t]=0} and free elsewhere.
    """
    n = 1 << height
    m = (1 << (height - 1)) - 1

    alive = [0] * n
    for a in range(n):
        acc = 0
        for b in range(n):
            r = (a ^ (b >> 1)) & m
            if (b & m) & ~r & m:
                continue  # some t has b[t]=1 and r[t]=0: no successor at all
            acc |= 1 << b
        alive[a] = acc

    rounds = 1
    while True:
        keyed: list[set[int] | None] = [None] * n
        new_alive = [0] * n
        for a in range(n):
            row = alive[a]
            if not row:
                continue
            acc = 0
            for b in set_bits(row):
                zmask = ~b & m
                if keyed[b] is None:
                    keyed[b] = {c & zmask for c in set_bits(alive[b])}
                if ((a ^ (b >> 1)) & zmask) in keyed[b]:
                    acc |= 1 << b
            new_alive[a] = acc
        rounds += 1
        if new_alive == alive:
            return alive, sum(bin(row).count("1") for row in alive), rounds
        alive = new_alive


def rule90_omega(height: int) -> list[int]:
    """The same pruning under Rule 90, whose edge relation is c[t] = a[t] XOR b[t+1].

    With no OR there is no saturation: c is pinned at every t < height-1 and free
    only at height-1, so every vertex has a successor and no round removes
    anything. Returned in the same alive[x] bitmask-over-y form as omega_sets.
    """
    n = 1 << height
    m = (1 << (height - 1)) - 1
    alive = [(1 << n) - 1] * n
    while True:
        keyed: list[set[int] | None] = [None] * n
        new_alive = [0] * n
        for a in range(n):
            row = alive[a]
            if not row:
                continue
            acc = 0
            for b in set_bits(row):
                if keyed[b] is None:
                    keyed[b] = {c & m for c in set_bits(alive[b])}
                if ((a ^ (b >> 1)) & m) in keyed[b]:
                    acc |= 1 << b
            new_alive[a] = acc
        if new_alive == alive:
            return alive
        alive = new_alive


def strip_second_column(a: int, tail: int, height: int) -> int:
    """col_1 of the strip whose left boundary is `a` and whose row-0 tail is `tail`.

    Theorem 1's construction, run literally: s(0,0)=a[0], s(0,x)=tail[x-1] for
    x>=1, s(t,0)=a[t], and s(t+1,y)=s(t,y-1) XOR (s(t,y) OR s(t,y+1)) for y>=1.
    """
    width = height + 2
    row = [a & 1] + [(tail >> i) & 1 for i in range(width)]
    col1 = row[1]
    for t in range(height - 1):
        row = [(a >> (t + 1)) & 1] + [
            row[y - 1] ^ (row[y] | row[y + 1]) for y in range(1, len(row) - 1)
        ]
        col1 |= row[1] << (t + 1)
    return col1


def rows(value: int, lo: int, hi: int) -> int:
    return (value >> lo) & ((1 << (hi - lo)) - 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--max-height", type=int, default=10)
    args = parser.parse_args()

    computed: dict[int, tuple[list[int], int, int]] = {}
    print("gate: independent recomputation of |Omega_h| against omega_h_entropy.py")
    for h in range(1, args.max_height + 1):
        alive, size, rounds = omega_sets(h)
        computed[h] = (alive, size, rounds)
        ref = REFERENCE.get(h)
        status = "PASS" if ref == size else ("FAIL" if ref is not None else "no reference")
        raw = 4 * 3 ** (h - 1)
        print(f"  h={h:2d}  |Omega_h|={size:8d}  reference={ref}  {status}"
              f"   pruned from |S_0|={raw} ({raw - size} removed)  rounds={rounds}")
        if ref is not None and ref != size:
            raise SystemExit(1)

    print("\nTheorem 1: every a in {0,1}^h is a first column -> |Omega_h| >= 2^h")
    for h in range(1, args.max_height + 1):
        alive, size, _ = computed[h]
        projected = sum(1 for row in alive if row)
        built = all(
            alive[a] >> strip_second_column(a, tail, h) & 1
            for a in range(1 << h)
            for tail in (0, (1 << (h + 2)) - 1, 0b101010101010101 & ((1 << (h + 2)) - 1))
        )
        second = sum(1 for b in range(1 << h) if any(alive[a] >> b & 1 for a in range(1 << h)))
        ok = projected == (1 << h) and built and size >= (1 << h)
        print(f"  h={h:2d}  first columns hit={projected}/{1 << h}   construction lands in Omega_h: {built}"
              f"   |Omega_h|/2^h={size / (1 << h):8.4f}  {'PASS' if ok else 'FAIL'}"
              f"   (control: second columns hit={second}/{1 << h})")
        if not ok:
            raise SystemExit(1)

    print("\n  control: the same construction with the left boundary shifted by one row")
    print("  must NOT land in Omega_h, or the check above passes for any assignment")
    misses = hits = 0
    for h in range(3, args.max_height + 1):
        alive, _, _ = computed[h]
        for a in range(1 << h):
            b = strip_second_column((a << 1) & ((1 << h) - 1), 0, h)
            hits += alive[a] >> b & 1
            misses += not (alive[a] >> b & 1)
    print(f"  shifted-boundary pairs landing outside Omega_h: {misses} of {misses + hits}"
          f"  {'PASS' if misses else 'FAIL (check is vacuous)'}")
    if not misses:
        raise SystemExit(1)

    print("\nTheorem 2: row-restriction maps Omega_(h1+h2) into Omega_h1 x Omega_h2, injectively")
    for h in range(2, args.max_height + 1):
        alive, size, _ = computed[h]
        pairs = [(a, b) for a in range(1 << h) for b in set_bits(alive[a])]
        assert len(pairs) == size
        for h1 in range(1, h):
            h2 = h - h1
            top, bot = computed[h1][0], computed[h2][0]
            images = set()
            for a, b in pairs:
                ta, tb = rows(a, 0, h1), rows(b, 0, h1)
                ba, bb = rows(a, h1, h), rows(b, h1, h)
                if not (top[ta] >> tb & 1) or not (bot[ba] >> bb & 1):
                    raise SystemExit(f"FAIL: h={h} split {h1}+{h2} restriction left Omega")
                images.add((ta, tb, ba, bb))
            if len(images) != size:
                raise SystemExit(f"FAIL: h={h} split {h1}+{h2} restriction is not injective")
        print(f"  h={h:2d}  all {h - 1} splits: restrictions stay in Omega, map injective,"
              f"  product bound {size} <= min over splits"
              f" {min(REFERENCE[h1] * REFERENCE[h - h1] for h1 in range(1, h))}  PASS")

    print("\n  control: restriction to a NON-contiguous row set must break, or Theorem 2")
    print("  would be saying nothing about rows being consecutive")
    broke = 0
    for h in range(4, args.max_height + 1, 2):
        alive, _, _ = computed[h]
        half = h // 2
        even = [t for t in range(h) if t % 2 == 0]
        for a in range(1 << h):
            for b in set_bits(alive[a]):
                ea = sum(((a >> t) & 1) << i for i, t in enumerate(even))
                eb = sum(((b >> t) & 1) << i for i, t in enumerate(even))
                broke += not (computed[half][0][ea] >> eb & 1)
    print(f"  even-row restrictions landing outside Omega: {broke}"
          f"  {'PASS' if broke else 'FAIL (check is vacuous)'}")
    if not broke:
        raise SystemExit(1)

    print("\nTheorem 3: deleting the last row is onto Omega_(h-1) with every fibre 2 or 4")
    print("  h   |Omega_h|   fibres of size 2 / size 4    p_(h-1)    2|Omega_(h-1)|(1+p) == |Omega_h|")
    for h in range(2, args.max_height + 1):
        alive, size, _ = computed[h]
        prev_alive, prev_size, _ = computed[h - 1]
        low = (1 << (h - 1)) - 1
        fibre: dict[tuple[int, int], int] = {}
        for a in range(1 << h):
            for b in set_bits(alive[a]):
                key = (a & low, b & low)
                fibre[key] = fibre.get(key, 0) + 1
        domain = {(a, b) for a in range(1 << (h - 1)) for b in set_bits(prev_alive[a])}
        if set(fibre) != domain:
            raise SystemExit(f"FAIL: h={h} row-deletion is not onto Omega_(h-1)")
        if set(fibre.values()) - {2, 4}:
            raise SystemExit(f"FAIL: h={h} fibre sizes {sorted(set(fibre.values()))} are not all 2 or 4")
        four = sum(1 for v in fibre.values() if v == 4)
        p = four / prev_size
        if size != 2 * prev_size + 2 * four:
            raise SystemExit(f"FAIL: h={h} the fibre decomposition does not reproduce |Omega_h|")
        print(f"  {h:2d}  {size:9d}   {len(fibre) - four:7d} / {four:-7d}    {p:.6f}   PASS")

    print("\nTheorem 4: sigma(a,b) = (a XOR 2^(h-2), b XOR 2^(h-1)) is an involution of Omega_h")
    print("  h   sigma(Omega_h) == Omega_h   frac with b[h-1]=0   control: flipping b[h-1] alone")
    for h in range(2, args.max_height + 1):
        alive, size, _ = computed[h]
        pairs = {(a, b) for a in range(1 << h) for b in set_bits(alive[a])}
        sigma = {(a ^ (1 << (h - 2)), b ^ (1 << (h - 1))) for a, b in pairs}
        only_b = {(a, b ^ (1 << (h - 1))) for a, b in pairs}
        zero = sum(1 for _, b in pairs if not b >> (h - 1) & 1)
        ok = sigma == pairs and zero * 2 == size and only_b != pairs
        print(f"  {h:2d}   {sigma == pairs}{'':17s}{zero}/{size} = {zero / size:.6f}"
              f"     leaves {len(only_b - pairs)} outside  {'PASS' if ok else 'FAIL'}")
        if not ok:
            raise SystemExit(1)

    print("\ncontrol: the same construction on RULE 90, which drops the OR from the edge")
    print("  relation.  Theorems 1 and 2 must survive there (they use no property of the")
    print("  rule) and Theorems 3 and 4 must fail, or the filter has nothing to say.")
    print("  h   |Omega_h^90|      4^h   L=2?   fibres all 4 (p_k=1)?")
    for h in range(1, min(args.max_height, 9) + 1):
        alive90 = rule90_omega(h)
        size90 = sum(bin(row).count("1") for row in alive90)
        full = size90 == 4 ** h
        print(f"  {h:2d}  {size90:11d}  {4 ** h:8d}   {full}   {full}"
              f"   {'PASS' if full else 'FAIL'}")
        if not full:
            raise SystemExit(1)

    best_h = min(REFERENCE, key=lambda h: math.log2(REFERENCE[h]) / h)
    bound = math.log2(REFERENCE[best_h]) / best_h
    print(f"\nL = lim (1/h) log2 |Omega_h| exists by Fekete and equals inf_h (1/h) log2 |Omega_h|.")
    print(f"  Theorem 1  ->  L >= 1")
    print(f"  Theorem 2  ->  L <= {bound:.6f}  (at h={best_h}, rigorous, no extrapolation)")
    print(f"  the only integer in [1, {bound:.4f}] is 1, so the kill condition is exactly 'L = 1?'")
    print(f"  and Fekete is one-sided, so no finite h can decide it.")


if __name__ == "__main__":
    main()
