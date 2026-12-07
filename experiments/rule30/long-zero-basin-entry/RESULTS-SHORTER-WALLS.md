# Shorter zero walls: exact thresholds of the single-run-pair entry argument

Dated 2026-09-29. Question and pre-registered criteria:
[SCOPE-SHORTER-WALLS.md](SCOPE-SHORTER-WALLS.md). Notation follows
[RESULTS.md](RESULTS.md): `G_b` is the driven right-half-line Rule 30 update
with wall bit `b`, `[u]` is the prefix cylinder, `C=[10101]`.

The zero-run constant 22 of `RESULTS.md` is not sharp. The uniform family
statement holds with 21 and fails, for this argument and every prefix-cylinder
target, at 20. For single-run necklaces `1^a0^b` the argument closes exactly
for `b` at or above a threshold depending on `a`, which removes 46 of the 168
residual necklaces and leaves 122.

## 1. Closure criterion

For a necklace `1^a0^b` the single-run-pair argument closes when some nonempty
prefix word `u` satisfies

```text
(E) G_0^b G_1^a G_0^b(X) subseteq [u]      for every infinite right row X,
(R) G_0^b G_1^a([u])     subseteq [u],
(D) the before-update samples x_1 at the a+b times of one block 1^a0^b
    started in [u] are the same for every row in [u].
```

Given any onset of the periodic wall `(1^a0^b)^infinity`, a later window
`0^b 1^a 0^b` enters `[u]` by (E); every later block returns by (R) and emits
the same neighbor samples by (D). The first-neighbor trace is therefore
eventually periodic with period `a+b` and independent of the initial row, and
the center-period exclusion of `RESULTS.md` section 4 (adjacent-column
obstruction) applies verbatim. (E) and (R)+(D) are each one UNSAT statement on
a complete shrinking cone of initial width `H+|u|`, `H` the number of wall
updates, with no artificial boundary and no refreshed tail; (R)+(D) is one
formula whose final clause asks for a trace deviation or a final prefix
outside `u`.

## 2. Necklace thresholds

**Shorter-wall necklace theorem.** For `1<=a<=8` and `1<=b<=22`, the
single-run-pair argument closes for `1^a0^b` exactly when `b>=b*(a)`, where

```text
a:      1   2   3   4   5   6   7   8
b*(a): 11  10  21  10  19  19  21  19
```

The target cylinder is `[101]` for `(1,11..19)`, `(2,10..18)` and
`(4,10..18)`, and `[10101]` for every other closing case. Consequently the
following 46 residual necklaces are excluded as eventual center periods of
every nonzero left-finite Rule 30 diagram, for every onset:

```text
1^1 0^b, 11<=b<=21   (11 words)      1^5 0^b, 19<=b<=21   (3)
1^2 0^b, 10<=b<=21   (12)            1^6 0^b, 19<=b<=21   (3)
1^3 0^21             (1)             1^7 0^21             (1)
1^4 0^b, 10<=b<=21   (12)            1^8 0^b, 19<=b<=21   (3)
```

The residual single one-run/zero-run family becomes the 122 words
`1^a0^b` with `b<b*(a)`: `b<=10,9,20,9,18,18,20,18` for `a=1,...,8`.

Status: proved. Each of the 54 closing pairs (the 46 above plus the eight
`b=22` controls, which re-derive `RESULTS.md` (1) with its return) has two
saved RUP traces in `certificates/short/` deriving the empty clause, replayed
addition by addition by the watched-literal checker of
[verify_entry.py](verify_entry.py) against CNFs rebuilt independently in
[verify_shorter_walls.py](verify_shorter_walls.py) from the numbered rule
table with a closed-form variable index. The deduction from (E),(R),(D) to
the exclusion is the written argument of section 1.

With target `C=[10101]` alone, entry (E) holds exactly for `b>=20` when
`a=1`, `b>=19` when `a in {2,4,5,6,8}`, and `b>=21` when `a in {3,7}`.

## 3. Uniform family at zero runs 21

**Uniform 21-wall theorem.** Let a prescribed eventually periodic wall have a
nonconstant period word whose cyclic zero runs all have length at least 21,
with arbitrary positive one-run lengths. For every initial infinite right row
the first-neighbor trace is eventually periodic with the wall period and is
the same for all rows; such words are not eventual center periods of any
nonzero left-finite Rule 30 diagram. This replaces 22 by 21 in the fourth
family of record r30-reset-mask-periodic-word-families.

Proof. Certified: `G_0^21 G_1^L G_0^21(X) subseteq C` and (R)+(D) at `b=21`
for `L=1..5` (the necklace certificates `a=L, b=21`), and

```text
G_0^21 G_1^6(X) subseteq C   for every right row X.              (8)
```

For `L>=6`, `G_1^L(X)=G_1^6(G_1^(L-6)X)`, so (8) gives entry for every leading
zero block and the return from `C` through `1^L 0^21`. Longer leading zero
blocks are absorbed into `X`; longer trailing zero blocks preserve `C`, which
is fixed by `G_0`. Neighbor-trace determinacy from `C` for every `L` and every
zero run of length at least `d(L)<=4` is `RESULTS.md` equations (4)-(7). The
remaining steps are `RESULTS.md` section 4 unchanged. Status: proved, with (8)
certified by `certificates/short/family_F_Z21_L6.rup.gz`. The certified
`L0=6` is smaller than the `9+19` of the written capture argument; the
certificate is the proof, not an extrapolation of it.

## 4. Certified failures just below each threshold

**Single-pair failure below the thresholds.** For every `a<=8` and every
`b<b*(a)` (122 pairs), no nonempty prefix cylinder satisfies (E),(R),(D).
Status: refuted as an argument, each case certified by concrete finite rows
replayed by direct simulation, not by a solver timeout. Let `w(a,b)` be the
maximal output prefix that (E) determines. Two witness rows have outputs that
agree on `w` and differ at bit `|w|+1`, so no target longer than `w` or
disagreeing with `w` survives (E); every prefix of `w` has a row in that
cylinder whose block either leaves it or changes a neighbor sample.

At the first failing `b=b*(a)-1` the witnesses are as follows (rows are
printed site one first, over the complete cone; the escape rows for `C` are
full-window counterexamples to (E) with target `10101`):

| `(a,b)` | `w` | `C`-escape: final prefix | failing mode per candidate `u` ("leaves": replayed escape row; "returns": (R) holds by solver verdict only) |
|---|---|---|---|
| (1,10) | `1` | `11001` | `u=1`: leaves `[1]` |
| (2,9) | `1` | `10100` | `u=1`: returns, sample at time 2 varies |
| (3,20) | `101` | `10110` | `1`,`10`,`101`: each leaves its cylinder |
| (4,9) | `1` | `10100` | `u=1`: returns, sample at time 2 varies |
| (5,18) | `101` | `10110` | `1` leaves; `10`,`101` return, samples vary |
| (6,18) | `101` | `10110` | all three return; samples vary |
| (7,20) | `101` | `10110` | all three return; samples vary |
| (8,18) | `101` | `10110` | all three return; samples vary |

The escaping rows for `C` over the complete cone of `0^b 1^a 0^b` at
`b=b*(a)-1`, and a witness row against target `[1]` for the block `1^a0^b`
(a row in `[1]` that leaves it, or keeps it with a varying sample), are

```text
(a,b)   C-escape row (final prefix)                                    u=1 witness row
(1,10)  11110011100001000010011111 (11001)                             111111111111
(2,9)   1111111111111111111111111 (10100)                              111111111111
(3,20)  000000000000000010010001101100011111111111111111 (10110)       101101101101101101101111
(4,9)   111111111111111111111111111 (10100)                            11111111111111
(5,18)  0000000000000000000000000000111111111111111111 (10110)         110101110101110110000011
(6,18)  00000000000000000000000011001111111111111111111 (10110)        1111111111111111111111111
(7,20)  0000000000000000111001110000100110110110100010000000 (10110)   1111111111111111111111111111
(8,18)  0011110011100100100110000001100000111111111111111 (10110)      111111111111111111111111111
```

At `(1,19)`, where the target `[101]` still closes, the 44-cell row
`00000000000000011111100110011111111111111111` ends at `10110`. All witness
rows are stored in `shorter_walls_results.json`.

Since `(3,20)` and `(7,20)` fail for every prefix target, no common target
can close the family argument of section 3 at zero runs 20: 21 is the exact
threshold of this argument for the uniform family.

Computed without certificate (solver verdict only): in 60 of the 122 failing
pairs, some candidate `u` satisfies (R) by itself and fails only (D), as in
the rows marked "returns" above. There the returning cylinder does not fix
the neighbor samples; the trace depends on cells beyond `u`.

## 5. Scope and non-implications

Proved: section 2 exclusions and section 3. Computed and verified: the
per-`a` closing sets are intervals `[b*(a),22]` and every failure witness.
Not claimed: a failure of this argument is not a proof that the neighbor trace
of `1^a0^b` is aperiodic. Entry over several periods, into a finite union of
cylinders, into a cylinder fixing non-contiguous sites, or a finite-state
tracking of the extra cells in the (R)-only cases, is untested here; the
122 remaining necklaces stay open, including `1^1 0^1` and `1^1 0^3` (compare
record r30-bc-0001-three-state-invariant). The maximal determined prefix
`w(a,b)` is not monotone in `b` (for `a=3` it is `10` at `b=16`, `1` at
`b=17`, `1010` at `b=19`, `101` at `b=20`). Nothing here addresses all-period
P1, P2 or P3.

Negative controls rejected by the verifier: a premature empty clause, a trace
missing its empty clause, the `(1,21)` entry certificate against a Rule 90
CNF, its return certificate against target `10100`, the family certificate
against `L0=5`, and the `(3,21)` entry certificate against the `(3,20)` entry
formula, which is satisfiable by the replayed escape row of section 4.

## 6. Reproduction

From the repository root:

```sh
uv run --no-project python experiments/rule30/long-zero-basin-entry/verify_shorter_walls.py
```

checks every certificate and witness without a solver and writes
`shorter_walls_verification.json` with sha256 of this report, the results
file and every certificate. Regeneration (PySAT CaDiCaL 1.5.3, under a minute):

```sh
cd experiments/rule30/long-zero-basin-entry
uv run --no-project python build_shorter_walls.py necklaces
uv run --no-project python build_shorter_walls.py family
uv run --no-project python build_shorter_walls.py extras
```
