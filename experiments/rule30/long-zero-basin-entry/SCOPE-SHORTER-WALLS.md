# Scope: shorter zero walls for the long-zero entry argument

Dated 2026-09-29. Written before any computation for this question.

## Question

`RESULTS.md` proves `G_0^22 G_1^L G_0^22(X) subseteq [10101]` for `L=1..8`
by RUP-checked complete-cone certificates, plus the return argument
(equation (3) and section 3), and leaves the 168 necklaces `1^a0^b`,
`1<=a<=8`, `1<=b<=21` as a residual of the single one-run/zero-run family.
The constant 22 was never claimed sharp. The question here: for each
`a` and each `b` from 21 downward, does the same single-run-pair argument
close for the necklace `1^a0^b`, allowing any prefix cylinder `[u]` as target?

## Precise closure criterion for one necklace `1^a0^b`

The argument closes for `(a,b)` if some nonempty prefix word `u` satisfies

- (E) entry: `G_0^b G_1^a G_0^b(X) subseteq [u]` for every infinite right row `X`;
- (R) return: `G_0^b G_1^a([u]) subseteq [u]`;
- (D) determinacy: the before-update first-neighbor samples `x_1` at the
  `a+b` times of one block `1^a0^b` started in `[u]` are the same for every
  row in `[u]`.

(E)+(R)+(D) give, for every initial right row and any onset, a
first-neighbor trace that is eventually periodic with period `a+b` and
independent of the row. The center-period exclusion of `RESULTS.md`
section 4 then removes `1^a0^b` from the residual family. Each of (E),
(R)+(D) is an UNSAT statement on a complete finite cone and is certified by
a saved RUP trace checked by the existing independent checker.

Candidate targets: (E) forces `u` to be a prefix of the maximal determined
output prefix `w(a,b)` of `G_0^b G_1^a G_0^b` (bit `j` of `w` is determined
when one value is UNSAT). Every prefix of `w` is tried. Failure for
`(a,b)` is certified only when (i) bit `|w|+1` has two concrete witness rows
with different values, so no longer prefix target exists, and (ii) every
prefix `u` of `w` has a concrete witness row violating (R) or (D), replayed
by direct simulation. The target `[10101]` is recorded separately, with a
concrete escaping row at every failing `(a,b)`.

## Secondary: the uniform family threshold

For target `[10101]`, the smallest `Z` for which the family statement
"every nonconstant periodic word with all cyclic zero runs `>=Z`" still
follows by the same proof: (E) for `L<L0`, `G_0^Z G_1^(L0)(X) subseteq
[10101]` for all `X` (covers all `L>=L0` entries and returns), and (R) for
`L<L0`; (D) and zero-wall invariance of `10101` are already exact in
`RESULTS.md` section 3. `L0` is searched up to 40.

## Pre-registered outcomes

- Success for `(a,b)`: both certificates verified. The necklace is removed.
- Failure for `(a,b)`: certified witnesses as above, never a timeout. A
  solver timeout is reported as undecided, not as failure.
- Kill: if `b=21` already fails for every `a`, the constant 22 is sharp for
  this argument and the result is purely negative.

## What an outcome would and would not imply

A closing `(a,b)` excludes `(1^a0^b)^infinity` as an eventual center period
of any nonzero left-finite Rule 30 diagram, for every onset. A failing
`(a,b)` refutes only this single-pair prefix-cylinder argument; it does not
show the neighbor trace is aperiodic, since entry could occur over several
periods or into a non-cylinder set. Nothing here addresses all-period P1,
P2 or P3. Only prefix cylinders are considered; cylinders fixing
non-contiguous positions are out of scope.
